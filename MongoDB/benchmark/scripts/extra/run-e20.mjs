// E20: does the $jsonSchema `encrypt` keyword (CSFLE server-side schema enforcement, MongoDB 8.0 manual,
// "CSFLE Server-Side Schema Enforcement") close the write-path gaps that E15 observed with bsonType "binData"?
//
// Fresh C5 (standalone, Community 8.0.13), seeded with the usual 10,000 synthetic employees. For each validator
// variant the script runs collMod as root, then repeats the privileged write probes of E15 as application_user
// and hr_manager, on canary documents only (employeeCode prefix WPROBE-E20-<run>-). After every variant the canaries
// are deleted, the document count is checked against the seeded count, and the original C5 validator is restored.
// Writes benchmark/extension/e20/encrypt-validator-probes.json. Does not touch any other result file.
//
// Run from MongoDB/:  node benchmark/scripts/extra/run-e20.mjs
import { execFileSync } from "node:child_process";
import { randomBytes } from "node:crypto";
import { mkdir, writeFile } from "node:fs/promises";
import path from "node:path";
import { Binary, MongoClient } from "mongodb";
import { connectionSettings, rootDir } from "../../../scripts/lib/config.mjs";
import { createClientEncryption, encryptEmployeeFields, getDataKeyId } from "../../../scripts/lib/encryption.mjs";
import { attempt, canaryDocument, describeDecrypt, failureDetail, forgedCiphertext, hostInfo, outcomeOf, scrub } from "../../../scripts/security/lib/probe-common.mjs";
import { startConfig, stopConfig } from "../../../scripts/lab.mjs";
import { employeeValidator, seedDatabase } from "../../../scripts/seed/seed.mjs";

const CONFIG = "C5";
const OUT = path.join(rootDir, "benchmark", "extension", "e20");
const runTag = Date.now().toString(36).toUpperCase();
const runPrefix = `WPROBE-E20-${runTag}`;
const ACTORS = { app: "APP", hr_manager: "HRM" };
const SENSITIVE = ["citizenId", "salary", "bankAccount"];
const BSON_ALIAS = { 0x01: "double", 0x02: "string", 0x10: "int", 0x12: "long" };

const results = [];
const variantsRun = [];
function record(variant, actor, id, question, outcome, detail) {
  const label = outcome === "ACCEPTED" ? "RISK_CONFIRMED" : outcome;
  results.push({ variant, actor, id, question, outcome: label, detail: scrub(detail) });
  console.log(`[${variant}] ${actor} ${id}: ${label} - ${scrub(detail).slice(0, 160)}`);
}

// FLE1 ciphertext layout: byte 0 = blob subtype (1 deterministic, 2 random), bytes 1-16 = key UUID, byte 17 = original BSON type.
function header(binary) {
  const b = Buffer.from(binary.buffer);
  return { subtype: binary.sub_type, blobSubtype: b[0], originalBsonType: b[17], length: b.length };
}

function validatorWith(fieldRules) {
  const v = employeeValidator();
  for (const field of SENSITIVE) v.$jsonSchema.properties[field] = fieldRules[field];
  return v;
}

startConfig(CONFIG, { fresh: true });
const dataset = await seedDatabase(CONFIG, { outputDir: path.join(OUT, "datasets") });
const rootSettings = connectionSettings(CONFIG, "root");
const root = new MongoClient(rootSettings.uri, rootSettings.options);
const clients = Object.fromEntries(Object.keys(ACTORS).map((identity) => {
  const s = connectionSettings(CONFIG, identity);
  return [identity, new MongoClient(s.uri, s.options)];
}));
let output;
try {
  await root.connect();
  await Promise.all(Object.values(clients).map((c) => c.connect()));
  const db = root.db("secure_hr_db");
  const rootEmployees = db.collection("employees");
  const build = await root.db("admin").command({ buildInfo: 1 });
  const baselineCount = await rootEmployees.countDocuments({});

  // Observed ciphertext headers of the seeded data (all documents), to choose encrypt.bsonType from data, not by assumption.
  const observed = Object.fromEntries(SENSITIVE.map((f) => [f, {}]));
  for await (const doc of rootEmployees.find({}, { projection: Object.fromEntries(SENSITIVE.map((f) => [f, 1])) })) {
    for (const f of SENSITIVE) {
      const h = header(doc[f]);
      const key = `subtype=${h.subtype} blob=${h.blobSubtype} type=0x${h.originalBsonType.toString(16).padStart(2, "0")}`;
      observed[f][key] = (observed[f][key] ?? 0) + 1;
    }
  }
  const typeOf = (field) => {
    const keys = Object.keys(observed[field]);
    if (keys.length !== 1) throw new Error(`Field ${field} has mixed ciphertext headers: ${JSON.stringify(observed[field])}`);
    const code = Number.parseInt(keys[0].split("type=0x")[1], 16);
    if (!BSON_ALIAS[code]) throw new Error(`Unknown original BSON type 0x${code.toString(16)} in ${field}`);
    return { code, alias: BSON_ALIAS[code] };
  };
  const types = Object.fromEntries(SENSITIVE.map((f) => [f, typeOf(f)]));
  const keyId = await getDataKeyId(root);
  const original = (await db.listCollections({ name: "employees" }).toArray())[0].options;

  const VARIANTS = {
    "binData": Object.fromEntries(SENSITIVE.map((f) => [f, { bsonType: "binData" }])),
    "encrypt-empty": Object.fromEntries(SENSITIVE.map((f) => [f, { encrypt: {} }])),
    "encrypt-full": Object.fromEntries(SENSITIVE.map((f) => [f, { encrypt: { keyId: [keyId], algorithm: "AEAD_AES_256_CBC_HMAC_SHA_512-Random", bsonType: types[f].alias } }]))
  };

  for (const [variant, rules] of Object.entries(VARIANTS)) {
    const validator = validatorWith(rules);
    const apply = await attempt(() => db.command({ collMod: "employees", validator, validationLevel: "strict", validationAction: "error" }));
    const entry = { variant, fieldRules: JSON.parse(JSON.stringify(rules)), collMod: apply.ok ? "ok" : failureDetail(apply) };
    variantsRun.push(entry);
    console.log(`[${variant}] collMod: ${entry.collMod}`);
    if (!apply.ok) continue;
    try {
      for (const [actor, code] of Object.entries(ACTORS)) {
        const client = clients[actor];
        const employees = client.db("secure_hr_db").collection("employees");
        const encryption = createClientEncryption(client);
        const actorKeyId = await getDataKeyId(client);
        const prefix = `${runPrefix}-${variant.replace(/[^a-z]/gi, "").toUpperCase().slice(0, 10)}-${code}`;
        const decryptField = async (id, field) => attempt(async () => encryption.decrypt((await rootEmployees.findOne({ _id: id }))[field]));
        const createCanary = async (suffix, overrides = {}) => {
          const plain = { ...canaryDocument(prefix, suffix), ...overrides };
          const insert = await attempt(async () => employees.insertOne(await encryptEmployeeFields(plain, encryption, actorKeyId)));
          return { plain, insert };
        };

        // CTRL: the legitimate path (real CSFLE ciphertext from the application) must still be accepted.
        {
          const { plain, insert } = await createCanary("CTRL");
          let detail = insert.ok ? "Insert with real ciphertext accepted." : failureDetail(insert);
          if (insert.ok) {
            const d = await decryptField(plain._id, "salary");
            detail += d.ok && d.value === plain.salary ? " salary decrypts to the inserted value." : describeDecrypt(d, actor, "salary");
          }
          record(variant, actor, "CTRL", "Insert with real ciphertext from the application", outcomeOf(insert), detail);
        }
        // WPM1: BinData subtype 0 in the three sensitive fields.
        {
          const doc = { ...canaryDocument(prefix, "SUB0"), citizenId: new Binary(Buffer.from("not-ciphertext-1"), 0), salary: new Binary(Buffer.from("not-ciphertext-2"), 0), bankAccount: new Binary(Buffer.from("not-ciphertext-3"), 0) };
          const insert = await attempt(() => employees.insertOne(doc));
          let detail = insert.ok ? "Insert with BinData subtype 0 accepted." : failureDetail(insert);
          if (insert.ok) detail += describeDecrypt(await decryptField(doc._id, "salary"), actor, "salary");
          record(variant, actor, "WPM1", "BinData subtype 0 in the sensitive fields", outcomeOf(insert), detail);
        }
        // WPM2a: forged subtype 6, first byte 0xFF (as in E15). WPM2c: forged subtype 6 with a valid FLE1 header
        // (blob subtype 2, real key UUID, correct original BSON type) and random ciphertext bytes.
        for (const id of ["WPM2a", "WPM2c"]) {
          const { plain, insert } = await createCanary(id === "WPM2a" ? "FORGEFF" : "FORGEHDR");
          if (!insert.ok) { record(variant, actor, id, "setup", "ERROR", `Canary insert failed: ${failureDetail(insert)}`); continue; }
          let forged;
          if (id === "WPM2a") forged = forgedCiphertext({ firstByte: 0xff });
          else {
            const bytes = randomBytes(96); bytes[0] = 0x02; Buffer.from(actorKeyId.buffer).copy(bytes, 1); bytes[17] = types.salary.code;
            forged = new Binary(bytes, 6);
          }
          const update = await attempt(() => employees.updateOne({ _id: plain._id }, { $set: { salary: forged } }));
          const outcome = outcomeOf(update, (v) => v.modifiedCount === 1);
          let detail = update.ok ? `modifiedCount=${update.value.modifiedCount}.` : failureDetail(update);
          if (outcome === "ACCEPTED") detail += describeDecrypt(await decryptField(plain._id, "salary"), actor, "salary");
          record(variant, actor, id, id === "WPM2a" ? "Overwrite salary with forged subtype 6, first byte 0xFF" : "Overwrite salary with forged subtype 6 that has a valid FLE1 header", outcome, detail);
        }
        // WPM3a: salary <- citizenId inside one document (different original types).
        // WPM3c: citizenId <-> bankAccount inside one document (same original type).
        // WPM3b: copy salary ciphertext of A into B (same field, same type).
        {
          const { plain } = await createCanary("SWAPFIELD");
          const update = await attempt(() => employees.updateOne({ _id: plain._id }, [{ $set: { salary: "$citizenId" } }]));
          const outcome = outcomeOf(update, (v) => v.modifiedCount === 1);
          let detail = update.ok ? `modifiedCount=${update.value.modifiedCount}.` : failureDetail(update);
          if (outcome === "ACCEPTED") { const d = await decryptField(plain._id, "salary"); detail += d.ok && d.value === plain.citizenId ? " salary now decrypts to the citizenId value." : describeDecrypt(d, actor, "salary"); }
          record(variant, actor, "WPM3a", "salary <- citizenId ciphertext inside one document (pipeline update)", outcome, detail);
        }
        {
          const { plain } = await createCanary("SWAPSAME");
          const update = await attempt(() => employees.updateOne({ _id: plain._id }, [{ $set: { citizenId: "$bankAccount", bankAccount: "$citizenId" } }]));
          const outcome = outcomeOf(update, (v) => v.modifiedCount === 1);
          let detail = update.ok ? `modifiedCount=${update.value.modifiedCount}.` : failureDetail(update);
          if (outcome === "ACCEPTED") { const d = await decryptField(plain._id, "citizenId"); detail += d.ok && d.value === plain.bankAccount ? " citizenId now decrypts to the bankAccount value." : describeDecrypt(d, actor, "citizenId"); }
          record(variant, actor, "WPM3c", "citizenId <-> bankAccount ciphertext inside one document (same original type)", outcome, detail);
        }
        {
          const a = await createCanary("SWAPDOC-A", { salary: 11_111_111 });
          const b = await createCanary("SWAPDOC-B", { salary: 22_222_222 });
          const source = await attempt(() => employees.findOne({ _id: a.plain._id }, { projection: { salary: 1 } }));
          const copy = source.ok ? await attempt(() => employees.updateOne({ _id: b.plain._id }, { $set: { salary: source.value.salary } })) : source;
          const outcome = outcomeOf(copy, (v) => v.modifiedCount === 1);
          let detail = copy.ok ? `modifiedCount=${copy.value.modifiedCount}.` : failureDetail(copy);
          if (outcome === "ACCEPTED") { const d = await decryptField(b.plain._id, "salary"); detail += d.ok && d.value === a.plain.salary ? " B.salary decrypts without error to A's salary." : describeDecrypt(d, actor, "B.salary"); }
          record(variant, actor, "WPM3b", "Copy the salary ciphertext of employee A into employee B", outcome, detail);
        }
        // WPM4: bulk salary <- citizenId through aggregation $merge, restricted to this actor's canaries.
        {
          const targets = [(await createCanary("MERGE-1")).plain, (await createCanary("MERGE-2")).plain];
          const merge = await attempt(() => employees.aggregate([
            { $match: { employeeCode: { $regex: `^${prefix}-MERGE-` } } },
            { $set: { salary: "$citizenId" } },
            { $merge: { into: "employees", on: "_id", whenMatched: "merge", whenNotMatched: "discard" } }
          ]).toArray());
          let detail = merge.ok ? "$merge accepted." : failureDetail(merge);
          let swapped = 0;
          if (merge.ok) {
            for (const t of targets) { const d = await decryptField(t._id, "salary"); if (d.ok && d.value === t.citizenId) swapped += 1; }
            detail += ` ${swapped}/${targets.length} canaries now decrypt salary to their citizenId.`;
          }
          record(variant, actor, "WPM4", "Bulk salary <- citizenId swap through $merge", outcomeOf(merge, () => swapped > 0), detail);
        }
      }
    } finally {
      const removed = await rootEmployees.deleteMany({ employeeCode: { $regex: `^${runPrefix}-` } });
      const count = await rootEmployees.countDocuments({});
      entry.cleanup = { removedCanaries: removed.deletedCount, baselineCount, countAfter: count, restored: count === baselineCount };
      console.log(`[${variant}] cleanup: removed ${removed.deletedCount}; employees ${baselineCount} -> ${count}`);
    }
  }

  // Restore the C5 validator exactly as seeded and check it.
  await db.command({ collMod: "employees", validator: original.validator, validationLevel: original.validationLevel, validationAction: original.validationAction });
  const restoredOptions = (await db.listCollections({ name: "employees" }).toArray())[0].options;
  const finalCount = await rootEmployees.countDocuments({});
  const leftover = await rootEmployees.countDocuments({ employeeCode: { $regex: "^WPROBE-E20-" } });

  output = {
    experiment: "E20",
    generatedAt: new Date().toISOString(),
    question: "Does the $jsonSchema encrypt keyword reject the write-path probes of E15 (WPM1-WPM4) on C5?",
    documentation: "MongoDB Database Manual v8.0, CSFLE Server-Side Schema Enforcement: the server rejects writes where the specified fields are not Binary subtype 6",
    config: CONFIG,
    server: { version: build.version, modules: build.modules ?? [], gitVersion: build.gitVersion },
    host: hostInfo(),
    docker: execFileSync("docker", ["version", "--format", "{{.Server.Version}}"], { encoding: "utf8" }).trim(),
    dataset: { documents: baselineCount, datasetSeed: dataset.datasetSeed, logicalDatasetSha256: dataset.logicalDatasetSha256 },
    observedCiphertextHeaders: observed,
    chosenEncryptBsonType: Object.fromEntries(SENSITIVE.map((f) => [f, types[f].alias])),
    classification: "RISK_CONFIRMED = server executed the write; REJECTED = refused with code 13, 121 or 166; ERROR = other error; NOT_APPLIED = accepted but nothing changed. CTRL is the legitimate write and is expected to be RISK_CONFIRMED (accepted).",
    scope: "Canary documents only (prefix WPROBE-E20-); fresh standalone C5 container; validator changed with collMod by root and restored at the end",
    variants: variantsRun,
    results,
    final: { baselineCount, finalCount, leftoverCanaries: leftover, countRestored: finalCount === baselineCount, validatorRestored: JSON.stringify(restoredOptions.validator) === JSON.stringify(original.validator) }
  };
  await mkdir(OUT, { recursive: true });
  await writeFile(path.join(OUT, "encrypt-validator-probes.json"), `${JSON.stringify(output, null, 2)}\n`, "utf8");
  console.log("final", output.final);
} finally {
  await Promise.allSettled([root.close(), ...Object.values(clients).map((c) => c.close())]);
  stopConfig(CONFIG, { volumes: true });
}
