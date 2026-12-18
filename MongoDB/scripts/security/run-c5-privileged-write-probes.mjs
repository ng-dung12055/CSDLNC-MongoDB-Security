// Residual-risk probes on C5 for the accounts that keep write access to employees:
// application_user ("app") and hr_manager. Both have find/insert/update/remove on employees and
// find on the key vault. The probes turn the "inferred from privileges" rows of the residual-risk
// table into observed results. Every operation is restricted to canary documents
// (employeeCode prefix WPROBE-PRIV-<run>-<actor>-) and all canaries are removed in a finally block.
// Writes benchmark/extension/security-write-probes/c5-privileged-write-probes.json only.
//
// Outcome RISK_CONFIRMED means the server executed the operation, i.e. the residual risk is real
// for that account; it is the expected result, not a lab failure.
import { mkdir, writeFile } from "node:fs/promises";
import path from "node:path";
import { Binary, MongoClient } from "mongodb";
import { connectionSettings, rootDir } from "../lib/config.mjs";
import { createClientEncryption, encryptEmployeeFields, getDataKeyId } from "../lib/encryption.mjs";
import { attempt, canaryDocument, describeDecrypt, failureDetail, forgedCiphertext, hostInfo, outcomeOf, scrub } from "./lib/probe-common.mjs";

const config = "C5";
const runTag = Date.now().toString(36).toUpperCase();
const runPrefix = `WPROBE-PRIV-${runTag}`;
const actors = ["app", "hr_manager"];
const actorCode = { app: "APP", hr_manager: "HRM" };

const clients = Object.fromEntries(["app", "hr_manager"].map((identity) => {
  const settings = connectionSettings(config, identity);
  return [identity, new MongoClient(settings.uri, settings.options)];
}));
const results = [];
let cleanup = null;

function record(actor, id, question, outcome, detail) {
  const label = outcome === "ACCEPTED" ? "RISK_CONFIRMED" : outcome;
  results.push({ actor, id, question, outcome: label, detail: scrub(detail) });
  console.log(`${actor} ${id}: ${label} - ${scrub(detail).slice(0, 170)}`);
}

try {
  await Promise.all(Object.values(clients).map((client) => client.connect()));
  const verifier = clients.hr_manager;
  const verifierEmployees = verifier.db("secure_hr_db").collection("employees");
  const verifierEncryption = createClientEncryption(verifier);
  const baselineCount = await verifierEmployees.countDocuments({});

  try {
    const verifierDecrypt = async (id, field) => {
      const document = await verifierEmployees.findOne({ _id: id });
      return attempt(() => verifierEncryption.decrypt(document[field]));
    };

    for (const actor of actors) {
      const client = clients[actor];
      const employees = client.db("secure_hr_db").collection("employees");
      const encryption = createClientEncryption(client);
      const keyId = await getDataKeyId(client);
      // employeeCode must match ^[A-Z0-9-]{3,80}$ ($jsonSchema), so no underscore in the actor code.
      const prefix = `${runPrefix}-${actorCode[actor]}`;
      const createCanary = async (suffix, overrides = {}) => {
        const plain = { ...canaryDocument(prefix, suffix), ...overrides };
        await employees.insertOne(await encryptEmployeeFields(plain, encryption, keyId));
        return plain;
      };

      // WPM1: BinData subtype 0 (not ciphertext) in the sensitive fields passes $jsonSchema bsonType "binData"?
      {
        const doc = { ...canaryDocument(prefix, "SUB0"), citizenId: new Binary(Buffer.from("not-ciphertext-1"), 0), salary: new Binary(Buffer.from("not-ciphertext-2"), 0), bankAccount: new Binary(Buffer.from("not-ciphertext-3"), 0) };
        const insert = await attempt(() => employees.insertOne(doc));
        let detail = insert.ok ? "Insert with BinData subtype 0 accepted by the validator." : failureDetail(insert);
        if (insert.ok) detail += describeDecrypt(await verifierDecrypt(doc._id, "salary"), "hr_manager", "salary");
        record(actor, "WPM1", "BinData subtype 0 in the sensitive fields passes $jsonSchema", outcomeOf(insert), detail);
      }

      // WPM2: overwrite salary with forged subtype 6, first byte 0xFF (pass-through branch) and 0x02 (error branch).
      for (const [id, firstByte] of [["WPM2a", 0xff], ["WPM2b", 0x02]]) {
        const plain = await createCanary(`FORGE${firstByte.toString(16).toUpperCase()}`);
        const update = await attempt(() => employees.updateOne({ _id: plain._id }, { $set: { salary: forgedCiphertext({ firstByte }) } }));
        const outcome = outcomeOf(update, (value) => value.modifiedCount === 1);
        let detail = update.ok ? `modifiedCount=${update.value.modifiedCount}.` : failureDetail(update);
        if (outcome === "ACCEPTED") detail += describeDecrypt(await verifierDecrypt(plain._id, "salary"), "hr_manager", "salary");
        record(actor, id, `Overwrite salary with forged ciphertext, first byte 0x${firstByte.toString(16).padStart(2, "0")}`, outcome, detail);
      }

      // WPM3a: swap fields inside one document. WPM3b: copy salary ciphertext from employee A to employee B.
      {
        const plain = await createCanary("SWAPFIELD");
        const update = await attempt(() => employees.updateOne({ _id: plain._id }, [{ $set: { salary: "$citizenId" } }]));
        const outcome = outcomeOf(update, (value) => value.modifiedCount === 1);
        let detail = update.ok ? `modifiedCount=${update.value.modifiedCount}.` : failureDetail(update);
        if (outcome === "ACCEPTED") {
          const decrypt = await verifierDecrypt(plain._id, "salary");
          detail += decrypt.ok && decrypt.value === plain.citizenId ? " hr_manager decrypts salary and gets the citizenId value." : describeDecrypt(decrypt, "hr_manager", "salary");
        }
        record(actor, "WPM3a", "Swap ciphertext between fields of one document (pipeline update)", outcome, detail);

        const a = await createCanary("SWAPDOC-A", { salary: 11_111_111 });
        const b = await createCanary("SWAPDOC-B", { salary: 22_222_222 });
        const source = await attempt(() => employees.findOne({ _id: a._id }, { projection: { salary: 1 } }));
        const copy = source.ok ? await attempt(() => employees.updateOne({ _id: b._id }, { $set: { salary: source.value.salary } })) : source;
        const copyOutcome = outcomeOf(copy, (value) => value.modifiedCount === 1);
        let copyDetail = copy.ok ? `modifiedCount=${copy.value.modifiedCount}.` : failureDetail(copy);
        if (copyOutcome === "ACCEPTED") {
          const decrypt = await verifierDecrypt(b._id, "salary");
          copyDetail += decrypt.ok && decrypt.value === a.salary ? " hr_manager decrypts B.salary without error and gets A's salary (one DEK, ciphertext not bound to the document)." : describeDecrypt(decrypt, "hr_manager", "B.salary");
        }
        record(actor, "WPM3b", "Copy the salary ciphertext of employee A into employee B", copyOutcome, copyDetail);
      }

      // WPM4: bulk field swap through aggregation $merge, restricted to this actor's canaries.
      {
        const targets = [await createCanary("MERGE-1"), await createCanary("MERGE-2")];
        const merge = await attempt(() => employees.aggregate([
          { $match: { employeeCode: { $regex: `^${prefix}-MERGE-` } } },
          { $set: { salary: "$citizenId" } },
          { $merge: { into: "employees", on: "_id", whenMatched: "merge", whenNotMatched: "discard" } }
        ]).toArray());
        let detail = merge.ok ? "$merge accepted." : failureDetail(merge);
        let swapped = 0;
        if (merge.ok) {
          for (const target of targets) {
            const decrypt = await verifierDecrypt(target._id, "salary");
            if (decrypt.ok && decrypt.value === target.citizenId) swapped += 1;
          }
          detail += ` ${swapped}/${targets.length} canaries now decrypt salary to their citizenId.`;
        }
        record(actor, "WPM4", "Bulk ciphertext swap through aggregation $merge into employees", outcomeOf(merge, () => swapped > 0), detail);
      }

      // WPM5: deleteMany on this actor's canaries (A2/SEC09 only block drop).
      {
        const before = await verifierEmployees.countDocuments({ employeeCode: { $regex: `^${prefix}-` } });
        const remove = await attempt(() => employees.deleteMany({ employeeCode: { $regex: `^${prefix}-` } }));
        record(actor, "WPM5", "deleteMany on employee documents (restricted to this actor's canaries)", outcomeOf(remove, (value) => value.deletedCount > 0),
          remove.ok ? `deletedCount=${remove.value.deletedCount} of ${before} canaries.` : failureDetail(remove));
      }
    }
  } finally {
    const removed = await verifierEmployees.deleteMany({ employeeCode: { $regex: `^${runPrefix}-` } });
    const finalCount = await verifierEmployees.countDocuments({});
    cleanup = { removedRemainingCanaries: removed.deletedCount, baselineCount, finalCount, restored: finalCount === baselineCount };
    console.log(`Cleanup: removed ${removed.deletedCount}; employees ${baselineCount} -> ${finalCount}`);
  }

  const outputDir = path.join(rootDir, "benchmark", "extension", "security-write-probes");
  await mkdir(outputDir, { recursive: true });
  await writeFile(path.join(outputDir, "c5-privileged-write-probes.json"), `${JSON.stringify({
    generatedAt: new Date().toISOString(),
    scriptRevision: 1,
    config,
    host: hostInfo(),
    actors: {
      app: "application_user (C5: find/insert/update/remove on employees; find on encryption.__keyVault; local KMS key on the client)",
      hr_manager: "hr_manager (C5: find/insert/update/remove on employees; find on encryption.__keyVault; local KMS key on the client)"
    },
    verifier: "hr_manager ClientEncryption",
    classification: "RISK_CONFIRMED = the server executed the operation (residual risk observed); REJECTED = refused with code 13, 121 or 166; ERROR = other error; NOT_APPLIED = accepted but nothing changed",
    scope: "Canary documents only, every filter restricted to the run prefix; one standalone C5 container; three sensitive fields share one DEK (keyAltName secure-hr-csfle-data-key)",
    results,
    cleanup
  }, null, 2)}\n`, "utf8");
} finally {
  await Promise.allSettled(Object.values(clients).map((client) => client.close()));
}
