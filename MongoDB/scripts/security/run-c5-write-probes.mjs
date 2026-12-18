// Write-path probes for the C5 hr_staff role.
// Questions: can hr_staff forge or corrupt sensitive ciphertext, swap ciphertext between fields,
// read base documents through a write command, or reach employees through aggregation stages,
// the view, the key vault, delete or collMod? Uses canary documents created by hr_manager and
// removes them in a finally block. Writes results to benchmark/extension/security-write-probes/
// and never touches the SEC01-SEC22 result files.
//
// Revision history (all 17/12/2026):
// 1  WP1-WP5; every error counted as REJECTED; random first byte.
// 2  Only code 13 counts as REJECTED; first byte 0x00; WP1b (subtype 0); corrected attacker metadata.
// 3  First byte 0xFF (0x00 is the FLE1 intent-to-encrypt marking, not "no subtype"); refusals classified
//    by code (13 RBAC, 121 $jsonSchema, 166 view); cleanup in finally; host info recorded;
//    WP6-WP9 added ($merge, $out, write to the view, key vault read, deleteOne, collMod).
// Scope note: on C5 after the RBAC revision every hr_staff write is refused by RBAC before the
// validator runs, so WP1b says nothing about $jsonSchema and subtype 0, and WP5 no longer tests
// the matchedCount oracle. Those questions are tested with privileged accounts in
// run-c5-privileged-write-probes.mjs.
import { mkdir, writeFile } from "node:fs/promises";
import path from "node:path";
import { MongoClient } from "mongodb";
import { connectionSettings, rootDir } from "../lib/config.mjs";
import { createClientEncryption, encryptEmployeeFields, getDataKeyId } from "../lib/encryption.mjs";
import { attempt, canaryDocument, describeDecrypt, failureDetail, forgedCiphertext, hostInfo, outcomeOf, scrub } from "./lib/probe-common.mjs";

const config = "C5";
const runTag = Date.now().toString(36).toUpperCase();
const codePrefix = `WPROBE-${runTag}`;
const outCollection = `wprobe_out_${runTag.toLowerCase()}`;

const manager = new MongoClient(connectionSettings(config, "hr_manager").uri, connectionSettings(config, "hr_manager").options);
const staff = new MongoClient(connectionSettings(config, "hr_staff").uri, connectionSettings(config, "hr_staff").options);
const results = [];
let cleanup = null;

function record(id, question, secureExpectation, outcome, detail) {
  // A refusal (RBAC, validator or view) is always the secure outcome for an hr_staff write.
  // ERROR is inconclusive and is never counted as secure.
  const secure = outcome === secureExpectation || outcome === "REJECTED";
  results.push({ id, question, secureExpectation, outcome, secure, detail: scrub(detail) });
  console.log(`${id}: ${outcome} (secure expectation: ${secureExpectation}) ${secure ? "OK" : outcome === "ERROR" ? "INCONCLUSIVE" : "GAP"} - ${scrub(detail).slice(0, 160)}`);
}

try {
  await Promise.all([manager.connect(), staff.connect()]);
  const managerDb = manager.db("secure_hr_db");
  const managerEmployees = managerDb.collection("employees");
  const staffDb = staff.db("secure_hr_db");
  const staffEmployees = staffDb.collection("employees");
  const staffDirectory = staffDb.collection("employees_directory");
  const encryption = createClientEncryption(manager);
  const keyId = await getDataKeyId(manager);
  const baselineCount = await managerEmployees.countDocuments({});

  try {
    const createCanary = async (suffix) => {
      const plain = canaryDocument(codePrefix, suffix);
      await managerEmployees.insertOne(await encryptEmployeeFields(plain, encryption, keyId));
      return plain;
    };
    const managerDecrypt = async (id, field) => {
      const document = await managerEmployees.findOne({ _id: id });
      return attempt(() => encryption.decrypt(document[field]));
    };

    // WP1 / WP1b: insert with forged BinData subtype 6 / subtype 0 in the three sensitive fields.
    for (const [id, subtype] of [["WP1", 6], ["WP1b", 0]]) {
      const forged = { ...canaryDocument(codePrefix, `FORGED${subtype}`), citizenId: forgedCiphertext({ subtype }), salary: forgedCiphertext({ subtype }), bankAccount: forgedCiphertext({ subtype }) };
      const insert = await attempt(() => staffEmployees.insertOne(forged));
      let detail = insert.ok ? `Insert accepted (subtype ${subtype}).` : failureDetail(insert);
      if (insert.ok) detail += describeDecrypt(await managerDecrypt(forged._id, "salary"), "hr_manager", "salary");
      record(id, `hr_staff inserts a document with forged BinData subtype ${subtype} in the sensitive fields`, "REJECTED", outcomeOf(insert), detail);
    }

    // WP2: overwrite salary with forged BinData.
    {
      const plain = await createCanary("OVERWRITE");
      const update = await attempt(() => staffEmployees.updateOne({ _id: plain._id }, { $set: { salary: forgedCiphertext() } }));
      const outcome = outcomeOf(update, (value) => value.modifiedCount === 1);
      let detail = update.ok ? `Update accepted; matchedCount=${update.value.matchedCount}, modifiedCount=${update.value.modifiedCount}.` : failureDetail(update);
      if (outcome === "ACCEPTED") detail += describeDecrypt(await managerDecrypt(plain._id, "salary"), "hr_manager", "salary");
      record("WP2", "hr_staff overwrites salary with forged ciphertext (integrity)", "REJECTED", outcome, detail);
    }

    // WP3: copy the citizenId ciphertext into salary with a pipeline update.
    {
      const plain = await createCanary("SWAP");
      const update = await attempt(() => staffEmployees.updateOne({ _id: plain._id }, [{ $set: { salary: "$citizenId" } }]));
      const outcome = outcomeOf(update, (value) => value.modifiedCount === 1);
      let detail = update.ok ? `Pipeline update accepted; modifiedCount=${update.value.modifiedCount}.` : failureDetail(update);
      if (outcome === "ACCEPTED") {
        const decrypt = await managerDecrypt(plain._id, "salary");
        detail += decrypt.ok && decrypt.value === plain.citizenId ? " hr_manager decrypts salary and gets the citizenId value." : describeDecrypt(decrypt, "hr_manager", "salary");
      }
      record("WP3", "hr_staff swaps ciphertext between sensitive fields via pipeline update", "REJECTED", outcome, detail);
    }

    // WP4: read a base document through findOneAndUpdate (requires find on employees).
    const famCanary = await createCanary("FAM");
    {
      const result = await attempt(() => staffEmployees.findOneAndUpdate({ _id: famCanary._id }, { $set: { active: true } }, { returnDocument: "after" }));
      const leaked = result.ok && result.value && ["citizenId", "salary", "bankAccount"].some((field) => Object.hasOwn(result.value, field));
      record("WP4", "hr_staff reads a base document through findOneAndUpdate", "REJECTED", outcomeOf(result),
        result.ok ? `findAndModify allowed; returned sensitive fields: ${leaked}.` : failureDetail(result));
    }

    // WP5: matchedCount oracle. After the RBAC revision this is refused by RBAC, so it no longer tests the oracle.
    {
      const plain = await createCanary("ORACLE");
      const guess = await encryption.encrypt(plain.salary, { keyId, algorithm: "AEAD_AES_256_CBC_HMAC_SHA_512-Random" });
      const update = await attempt(() => staffEmployees.updateOne({ _id: plain._id, salary: guess }, { $set: { active: true } }));
      const outcome = update.ok ? (update.value.matchedCount === 0 ? "NO_MATCH" : "MATCH") : outcomeOf(update);
      record("WP5", "hr_staff uses update matchedCount to test a guessed salary (randomized ciphertext)", "NO_MATCH", outcome,
        update.ok ? `matchedCount=${update.value.matchedCount} for a correct guess encrypted with a fresh IV.` : failureDetail(update));
    }

    // WP6: aggregation on the view with $merge into employees, restricted to one canary.
    {
      const result = await attempt(() => staffDirectory.aggregate([
        { $match: { employeeCode: famCanary.employeeCode } },
        { $set: { fullName: "WPROBE-MERGED" } },
        { $merge: { into: "employees", on: "_id", whenMatched: "merge", whenNotMatched: "discard" } }
      ]).toArray());
      record("WP6", "hr_staff writes into employees through $merge from the view", "REJECTED", outcomeOf(result),
        result.ok ? "$merge accepted." : failureDetail(result));
    }

    // WP7: aggregation on the view with $out into a new collection (never into employees).
    {
      const result = await attempt(() => staffDirectory.aggregate([
        { $match: { employeeCode: famCanary.employeeCode } },
        { $out: outCollection }
      ]).toArray());
      record("WP7", `hr_staff copies directory data out with $out into a new collection (${outCollection})`, "REJECTED", outcomeOf(result),
        result.ok ? `$out accepted; collection ${outCollection} created.` : failureDetail(result));
    }

    // WP8a: insert into the view. WP8b: read the key vault.
    {
      const insert = await attempt(() => staffDirectory.insertOne(canaryDocument(codePrefix, "VIEW")));
      record("WP8a", "hr_staff inserts into the employees_directory view", "REJECTED", outcomeOf(insert),
        insert.ok ? "Insert into the view accepted." : failureDetail(insert));
      const read = await attempt(() => staff.db("encryption").collection("__keyVault").findOne({}, { projection: { _id: 1 } }));
      record("WP8b", "hr_staff reads the key vault", "REJECTED", outcomeOf(read),
        read.ok ? `Key vault read allowed; document returned: ${read.value !== null}.` : failureDetail(read));
    }

    // WP9a: delete a canary. WP9b: collMod on employees with no options (a no-op if it were allowed).
    {
      const plain = await createCanary("DELETE");
      const remove = await attempt(() => staffEmployees.deleteOne({ _id: plain._id }));
      record("WP9a", "hr_staff deletes an employee document", "REJECTED", outcomeOf(remove, (value) => value.deletedCount === 1),
        remove.ok ? `deleteOne accepted; deletedCount=${remove.value.deletedCount}.` : failureDetail(remove));
      const collMod = await attempt(() => staffDb.command({ collMod: "employees" }));
      record("WP9b", "hr_staff runs collMod on employees (no options, no-op if allowed)", "REJECTED", outcomeOf(collMod),
        collMod.ok ? "collMod accepted (no options were given, so nothing changed)." : failureDetail(collMod));
    }
  } finally {
    // Cleanup runs even when a probe throws.
    const removed = await managerEmployees.deleteMany({ employeeCode: { $regex: `^${codePrefix}-` } });
    const finalCount = await managerEmployees.countDocuments({});
    // hr_manager has no listCollections privilege, so the $out target is judged from the WP7 outcome.
    const wp7 = results.find((r) => r.id === "WP7");
    const strayOut = wp7 ? wp7.outcome === "ACCEPTED" : "unknown (WP7 did not run)";
    cleanup = { removedProbeDocuments: removed.deletedCount, baselineCount, finalCount, restored: finalCount === baselineCount, strayOutCollectionExists: strayOut };
    console.log(`Cleanup: removed ${removed.deletedCount}; employees ${baselineCount} -> ${finalCount}; stray $out collection: ${strayOut}`);
  }

  const outputDir = path.join(rootDir, "benchmark", "extension", "security-write-probes");
  await mkdir(outputDir, { recursive: true });
  await writeFile(path.join(outputDir, "c5-write-probes.json"), `${JSON.stringify({
    generatedAt: new Date().toISOString(),
    scriptRevision: 3,
    config,
    host: hostInfo(),
    attacker: "hr_staff (C5 after the 17/12/2026 RBAC revision: find on employees_directory and departments only; no write on employees; no key vault access)",
    verifier: "hr_manager (C5: find/insert/update/remove on employees; find on encryption.__keyVault; holds local KMS key)",
    classification: "ACCEPTED = server executed it; REJECTED = refused with code 13 (RBAC), 121 ($jsonSchema) or 166 (view); ERROR = any other error (inconclusive, counted as not secure); NOT_APPLIED = accepted but nothing changed",
    forgedCiphertext: "96 random bytes with first byte 0xFF (not an FLE blob subtype value), BinData subtype 6 (WP1, WP2) or 0 (WP1b)",
    scopeNote: "Every hr_staff write is refused by RBAC before $jsonSchema runs, so WP1b does not test the validator and WP5 does not test the matchedCount oracle; see c5-privileged-write-probes.json",
    wp5Assumption: "Attacker already holds a candidate ciphertext; produced here with hr_manager's ClientEncryption because hr_staff has no key vault access",
    note: "Canary documents only; removed in a finally block. SEC01-SEC22 result files are not modified.",
    results,
    cleanup
  }, null, 2)}\n`, "utf8");
  console.log(`Not secure (gap or inconclusive): ${results.filter((r) => !r.secure).length}/${results.length}`);
} finally {
  await Promise.allSettled([manager.close(), staff.close()]);
}
