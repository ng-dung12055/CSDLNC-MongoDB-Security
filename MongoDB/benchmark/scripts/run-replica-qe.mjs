/**
 * Extension E5 – secured replica set + Queryable Encryption (QE).
 *
 * Part A  RS01-RS07: security of the replica set itself (internal auth with keyFile,
 *         TLS between members, ciphertext in secondaries and in the oplog).
 * Part B  QE (explicit, Community) vs plaintext and deterministic CSFLE on the same
 *         replica set: insert cost, equality lookup, range query, storage incl. QE
 *         metadata collections, snapshot frequency attack.
 * Part C  cost of write concern w:1 vs w:"majority" (durability, availability).
 *
 * Usage:  node benchmark/scripts/run-replica-qe.mjs     (starts rs0 fresh)
 * Output: benchmark/extension/replica-qe/replica-qe.json
 */
import { readFileSync } from "node:fs";
import { mkdir, writeFile } from "node:fs/promises";
import { fileURLToPath } from "node:url";
import path from "node:path";
import { Binary, ClientEncryption, Long, MongoClient } from "mongodb";
import { rootDir } from "../../scripts/lib/config.mjs";
import { createEmployee, mulberry32 } from "../../scripts/lib/dataset.mjs";
import { loadLocalMasterKey } from "../../scripts/lib/encryption.mjs";
import { RS_PORTS, rsSettings, startReplicaSet, stopReplicaSet } from "../../scripts/rs-lab.mjs";
import { frequencyAttack } from "./run-encrypted-query.mjs";
import { mean, percentile, round } from "./lib/statistics.mjs";
import { tConfidenceHalfWidth } from "./lib/inferential.mjs";

const outputDir = path.join(rootDir, "benchmark", "extension", "replica-qe");
const SIZE = Number(process.env.DATASET_SIZE ?? 10_000);
const SEED = Number(process.env.DATASET_SEED ?? 20_260_822);
const REPS = 5;
const LOOKUPS = 1000;
const RANGE_QUERIES = 100;
const INSERTS = 500;
const CONTENTION = 8;
const RANGE = { min: 0, max: 100_000_000, sparsity: Long.fromNumber(2), trimFactor: 6 };
const keyVaultNamespace = "encryption.__keyVault";
const DETERMINISTIC = "AEAD_AES_256_CBC_HMAC_SHA_512-Deterministic";
const RANDOM = "AEAD_AES_256_CBC_HMAC_SHA_512-Random";

const sleep = (ms) => new Promise((resolve) => setTimeout(resolve, ms));

async function attempt(callback) {
  try {
    return { ok: true, value: await callback() };
  } catch (error) {
    return { ok: false, error: String(error.message).replace(/\s+/g, " ").slice(0, 200) };
  }
}

async function withClient(uri, options, callback) {
  const client = new MongoClient(uri, { ...options, serverSelectionTimeoutMS: 5000 });
  try {
    await client.connect();
    return await callback(client);
  } finally {
    await client.close().catch(() => {});
  }
}

function summary(samples, perRun) {
  const sorted = [...samples].sort((a, b) => a - b);
  return { operations: samples.length, meanMs: round(mean(samples)), p50Ms: round(percentile(sorted, 0.5)), p95Ms: round(percentile(sorted, 0.95)), ci95Ms: round(tConfidenceHalfWidth(perRun)) };
}

async function measure(reps, count, operation, warmup = 20) {
  const all = [];
  const perRun = [];
  for (let rep = 1; rep <= reps; rep += 1) {
    for (let i = 0; i < warmup; i += 1) await operation(rep, -1 - i);
    const samples = [];
    for (let i = 0; i < count; i += 1) {
      const started = performance.now();
      await operation(rep, i);
      samples.push(performance.now() - started);
    }
    perRun.push(mean(samples));
    all.push(...samples);
  }
  return summary(all, perRun);
}

async function collectionStats(db, name) {
  const [stats] = await db.collection(name).aggregate([{ $collStats: { storageStats: {} } }]).toArray();
  return { documents: stats.storageStats.count, avgObjSizeBytes: stats.storageStats.avgObjSize ?? 0, dataSizeBytes: stats.storageStats.size, totalIndexSizeBytes: stats.storageStats.totalIndexSize };
}

// ---------------------------------------------------------------- Part A
async function replicaSetSecurity(employeesQeName) {
  const results = [];
  const test = async (id, expected, fn) => {
    const r = await attempt(fn);
    const outcome = r.ok ? r.value : { pass: false, actual: `error: ${r.error}` };
    results.push({ testId: id, expected, actual: outcome.actual, status: outcome.pass ? "PASS" : "FAIL", ...(outcome.lagMs ? { lagMs: outcome.lagMs.map((v) => (v === null ? null : Number(v.toFixed(1)))) } : {}) });
    console.log(`${id}: ${outcome.pass ? "PASS" : "FAIL"} – ${outcome.actual}`);
  };
  const root = rsSettings(0, "root");
  const caFile = path.join(rootDir, "certs", "generated", "ca.crt");

  await test("RS01", "3 thành viên khỏe; mỗi node bật keyFile + requireTLS", async () => withClient(root.uri, root.options, async (client) => {
    const status = await client.db("admin").command({ replSetGetStatus: 1 });
    const states = status.members.map((m) => `${m.name}=${m.stateStr}`).join(", ");
    const opts = [];
    for (let i = 0; i < 3; i += 1) {
      const s = rsSettings(i, "root");
      opts.push(await withClient(s.uri, s.options, (c) => c.db("admin").command({ getCmdLineOpts: 1 })));
    }
    const hardened = opts.every((o) => o.parsed.security?.keyFile && o.parsed.net?.tls?.mode === "requireTLS" && o.parsed.security?.javascriptEnabled === false);
    const healthy = status.members.every((m) => m.health === 1) && status.members.filter((m) => m.stateStr === "SECONDARY").length === 2;
    return { pass: hardened && healthy, actual: `${states}; keyFile+requireTLS+JS off trên 3/3 node: ${hardened}` };
  }));

  await test("RS02", "Đọc không xác thực trên secondary bị từ chối", async () => {
    const r = await attempt(() => withClient(`mongodb://127.0.0.1:${RS_PORTS[2]}/?directConnection=true&tls=true`, { tls: true, tlsCAFile: caFile },
      (c) => c.db("crypto_rs").collection(employeesQeName).findOne({}, { readPreference: "secondaryPreferred" })));
    return { pass: !r.ok, actual: r.ok ? "Đọc được" : `Rejected: ${r.error}` };
  });

  await test("RS03", "Kết nối không TLS tới thành viên bị từ chối", async () => {
    const r = await attempt(() => withClient(`mongodb://127.0.0.1:${RS_PORTS[1]}/?directConnection=true`, { serverSelectionTimeoutMS: 3000 }, (c) => c.db("admin").command({ ping: 1 })));
    return { pass: !r.ok, actual: r.ok ? "Kết nối được" : `Rejected: ${r.error}` };
  });

  await test("RS04", "Xác thực nội bộ: __system với keyFile sai bị từ chối, keyFile đúng được chấp nhận", async () => {
    const key = readFileSync(path.join(rootDir, "keys", "generated", "rs-keyfile"), "utf8").replace(/\s+/g, "");
    const uri = (password) => `mongodb://__system:${encodeURIComponent(password)}@127.0.0.1:${RS_PORTS[0]}/?directConnection=true&tls=true&authSource=local`;
    const wrong = await attempt(() => withClient(uri(`${key.slice(0, -4)}AAAA`), { tls: true, tlsCAFile: caFile }, (c) => c.db("admin").command({ ping: 1 })));
    const right = await attempt(() => withClient(uri(key), { tls: true, tlsCAFile: caFile }, (c) => c.db("admin").command({ connectionStatus: 1 })));
    const user = right.ok ? right.value.authInfo.authenticatedUsers.map((u) => `${u.user}@${u.db}`).join(",") : right.error;
    return { pass: !wrong.ok && right.ok, actual: `keyFile sai: ${wrong.ok ? "chấp nhận" : "từ chối"}; keyFile đúng: ${user}` };
  });

  await test("RS05", "Ghi w:majority được sao chép tới cả hai secondary (đo độ trễ áp dụng)", async () => {
    const marker = `RS05-${Date.now()}`;
    const written = performance.now();
    await withClient(root.uri, root.options, (c) => c.db("crypto_rs").collection("rs05").insertOne({ marker }, { writeConcern: { w: "majority" } }));
    const acked = performance.now() - written;
    const visibleAfter = [];
    for (const member of [1, 2]) {
      const s = rsSettings(member, "root");
      visibleAfter.push(await withClient(s.uri, s.options, async (c) => {
        for (let i = 0; i < 300; i += 1) {
          if (await c.db("crypto_rs").collection("rs05").findOne({ marker }, { readPreference: "secondaryPreferred" })) return performance.now() - written;
          await sleep(50);
        }
        return null;
      }));
    }
    const pass = visibleAfter.every((v) => v !== null);
    return { pass, actual: `ack w:majority sau ${acked.toFixed(1)} ms; đọc thấy trên mongo2 sau ${visibleAfter[0]?.toFixed(0)} ms, mongo3 sau ${visibleAfter[1]?.toFixed(0)} ms`, lagMs: visibleAfter };
  });

  await test("RS06", "Secondary và oplog chỉ chứa ciphertext của trường QE", async () => {
    const s = rsSettings(2, "root");
    return withClient(s.uri, s.options, async (c) => {
      const doc = await c.db("crypto_rs").collection(employeesQeName).findOne({}, { readPreference: "secondaryPreferred" });
      const ns = `crypto_rs.${employeesQeName}`;
      // QE inserts run as internal transactions, so the oplog holds them inside applyOps.
      const entry = await c.db("local").collection("oplog.rs").findOne({ $or: [{ ns, op: "i" }, { "o.applyOps.ns": ns }] }, { readPreference: "secondaryPreferred" });
      const inner = entry.op === "i" ? entry : entry.o.applyOps.find((x) => x.ns === ns && x.op === "i");
      const enc = (v) => v instanceof Binary && v.sub_type === 6;
      const pass = enc(doc.citizenId) && enc(doc.salary) && enc(inner.o.citizenId) && enc(inner.o.salary) && Array.isArray(doc.__safeContent__);
      return { pass, actual: `secondary: citizenId/salary subtype 6 = ${enc(doc.citizenId) && enc(doc.salary)}; oplog (${entry.op === "c" ? "applyOps" : "insert"}): ${enc(inner.o.citizenId) && enc(inner.o.salary)}; __safeContent__ = ${doc.__safeContent__?.length} tag` };
    });
  });

  await test("RS07", "Tài khoản ứng dụng không đọc được oplog và không cấu hình lại replica set", async () => {
    const app = rsSettings(0, "app");
    const oplog = await attempt(() => withClient(app.uri, app.options, (c) => c.db("local").collection("oplog.rs").findOne({})));
    const reconfig = await attempt(() => withClient(app.uri, app.options, (c) => c.db("admin").command({ replSetGetConfig: 1 })));
    return { pass: !oplog.ok && !reconfig.ok, actual: `oplog: ${oplog.ok ? "đọc được" : "từ chối"}; replSetGetConfig: ${reconfig.ok ? "được" : "từ chối"}` };
  });
  return results;
}

// ---------------------------------------------------------------- Part B
export async function runReplicaQe() {
  const rsStatus = await startReplicaSet({ fresh: true });
  const kmsProviders = { local: { key: loadLocalMasterKey() } };
  const root = rsSettings(0, "root");
  const plain = new MongoClient(root.uri, root.options);
  const encClient = new MongoClient(root.uri, { ...root.options, autoEncryption: { keyVaultNamespace, kmsProviders, bypassQueryAnalysis: true, extraOptions: { cryptSharedLibRequired: false, mongocryptdBypassSpawn: true } } });
  const output = { generatedAt: new Date().toISOString(), topology: rsStatus.members.map((m) => `${m.name} ${m.stateStr}`), datasetSize: SIZE, repetitions: REPS, contentionFactor: CONTENTION, rangeOptions: { ...RANGE, sparsity: 2 } };
  try {
    await plain.connect();
    await encClient.connect();
    const ce = new ClientEncryption(encClient, { keyVaultNamespace, kmsProviders });
    const db = plain.db("crypto_rs");
    const edb = encClient.db("crypto_rs");
    await db.dropDatabase();

    const random = mulberry32(SEED);
    const documents = Array.from({ length: SIZE }, (_, index) => createEmployee(index + 1, random));

    // keys
    const detKey = await ce.createDataKey("local", { keyAltNames: ["rs-deterministic"] });
    const { encryptedFields } = await ce.createEncryptedCollection(db, "employees_qe", {
      provider: "local",
      createCollectionOptions: { encryptedFields: { fields: [
        { path: "citizenId", bsonType: "string", keyId: null, queries: { queryType: "equality", contention: CONTENTION } },
        { path: "salary", bsonType: "int", keyId: null, queries: { queryType: "range", min: RANGE.min, max: RANGE.max, sparsity: 2, trimFactor: RANGE.trimFactor, contention: CONTENTION } },
        { path: "bankAccount", bsonType: "string", keyId: null }
      ] } }
    });
    const cidKey = encryptedFields.fields[0].keyId;
    const salKey = encryptedFields.fields[1].keyId;
    const bankKey = encryptedFields.fields[2].keyId;
    const qeInsert = async (d) => ({
      ...d,
      citizenId: await ce.encrypt(d.citizenId, { keyId: cidKey, algorithm: "Indexed", contentionFactor: CONTENTION }),
      salary: await ce.encrypt(d.salary, { keyId: salKey, algorithm: "Range", contentionFactor: CONTENTION, rangeOptions: RANGE }),
      bankAccount: await ce.encrypt(d.bankAccount, { keyId: bankKey, algorithm: "Unindexed" })
    });
    const detInsert = async (d) => ({
      ...d,
      citizenId: await ce.encrypt(d.citizenId, { keyId: detKey, algorithm: DETERMINISTIC }),
      salary: await ce.encrypt(d.salary, { keyId: detKey, algorithm: RANDOM }),
      bankAccount: await ce.encrypt(d.bankAccount, { keyId: detKey, algorithm: RANDOM })
    });

    // seed (throughput incl. client-side encryption), majority write concern (RS default)
    const seeds = {};
    const variants = {
      P: { coll: edb.collection("employees_p"), transform: async (d) => d },
      D: { coll: edb.collection("employees_d"), transform: detInsert },
      QE: { coll: edb.collection("employees_qe"), transform: qeInsert }
    };
    for (const [name, variant] of Object.entries(variants)) {
      const started = performance.now();
      for (let start = 0; start < SIZE; start += 500) {
        const batch = [];
        for (const d of documents.slice(start, start + 500)) batch.push(await variant.transform(d));
        await variant.coll.insertMany(batch, { ordered: true });
      }
      const ms = performance.now() - started;
      seeds[name] = { documents: SIZE, durationMs: round(ms, 1), docsPerSecond: round(SIZE / (ms / 1000), 1) };
      console.log("seeded", name, seeds[name]);
    }
    await db.collection("employees_p").createIndexes([{ key: { citizenId: 1 }, name: "ix_citizenId" }, { key: { salary: 1 }, name: "ix_salary" }]);
    await db.collection("employees_d").createIndex({ citizenId: 1 }, { name: "ix_citizenId" });
    output.seed = seeds;

    // single-document insert latency
    const insertLatency = {};
    for (const [name, variant] of Object.entries(variants)) {
      insertLatency[name] = await measure(REPS, INSERTS, async (rep, i) => {
        const { _id, ...d } = createEmployee(SIZE + 1 + rep * 100_000 + (i + 100), mulberry32(rep * 7 + i + 1000));
        await variant.coll.insertOne(await variant.transform({ ...d, employeeCode: `RSI-${name}-${rep}-${i}` }));
      }, 10);
      await variant.coll.deleteMany({ employeeCode: { $regex: "^RSI-" } });
      console.log("insert", name, insertLatency[name]);
    }
    output.insertLatency = insertLatency;

    // equality lookup by citizenId
    const pick = (rep) => mulberry32(SEED + rep * 31);
    const picks = {};
    const target = (rep, i) => {
      picks[rep] ??= pick(rep);
      return documents[Math.floor(picks[rep]() * SIZE)];
    };
    const equality = {};
    const eqOps = {
      P: async (d) => variants.P.coll.findOne({ citizenId: d.citizenId }),
      D: async (d) => {
        const found = await variants.D.coll.findOne({ citizenId: await ce.encrypt(d.citizenId, { keyId: detKey, algorithm: DETERMINISTIC }) });
        return found; // autoEncryption client decrypts the result
      },
      QE: async (d) => variants.QE.coll.findOne({ citizenId: await ce.encrypt(d.citizenId, { keyId: cidKey, algorithm: "Indexed", queryType: "equality", contentionFactor: CONTENTION }) })
    };
    for (const [name, op] of Object.entries(eqOps)) {
      for (const key of Object.keys(picks)) delete picks[key];
      equality[name] = await measure(REPS, LOOKUPS, async (rep, i) => {
        const d = target(rep, i);
        const found = await op(d);
        if (!found || found.employeeCode !== d.employeeCode || found.citizenId !== d.citizenId) throw new Error(`equality ${name} returned the wrong document`);
      });
      console.log("equality", name, equality[name]);
    }
    output.equality = equality;

    // range query on salary: [low, low + 2,000,000]
    const range = {};
    const rangeOps = {
      P: async (low, high) => variants.P.coll.find({ salary: { $gte: low, $lte: high } }, { projection: { _id: 1 } }).toArray(),
      QE: async (low, high) => variants.QE.coll.find(await ce.encryptExpression({ $and: [{ salary: { $gte: low } }, { salary: { $lte: high } }] },
        { keyId: salKey, algorithm: "Range", queryType: "range", contentionFactor: CONTENTION, rangeOptions: RANGE }), { projection: { _id: 1 } }).toArray()
    };
    const expected = (low, high) => documents.filter((d) => d.salary >= low && d.salary <= high).length;
    const bounds = (rep, i) => {
      const band = Math.floor(mulberry32(rep * 1000 + i + 17)() * 18);
      const low = 15_000_000 + band * 1_000_000;
      return [low, low + 2_000_000];
    };
    for (const [name, op] of Object.entries(rangeOps)) {
      range[name] = await measure(REPS, RANGE_QUERIES, async (rep, i) => {
        const [low, high] = bounds(rep, Math.max(i, 0));
        const rows = await op(low, high);
        if (rows.length !== expected(low, high)) throw new Error(`range ${name} returned ${rows.length}, expected ${expected(low, high)}`);
      }, 5);
      console.log("range", name, range[name]);
    }
    range.averageMatchedDocuments = round(mean(Array.from({ length: 50 }, (_, i) => expected(...bounds(1, i)))), 1);
    output.range = range;
    output.rangeNotPossible = { D: "salary randomized: không có vị từ khoảng trên server" };

    // explain
    const explainEq = async (coll, filter) => {
      const plan = await coll.find(filter).explain("executionStats");
      return { totalDocsExamined: plan.executionStats.totalDocsExamined, totalKeysExamined: plan.executionStats.totalKeysExamined, nReturned: plan.executionStats.nReturned };
    };
    output.plans = {
      P: await explainEq(db.collection("employees_p"), { citizenId: documents[0].citizenId }),
      QE: await explainEq(variants.QE.coll, { citizenId: await ce.encrypt(documents[0].citizenId, { keyId: cidKey, algorithm: "Indexed", queryType: "equality", contentionFactor: CONTENTION }) })
    };

    // storage
    await db.command({ fsync: 1 }).catch(() => {});
    const storage = {
      P: await collectionStats(db, "employees_p"),
      D: await collectionStats(db, "employees_d"),
      QE: await collectionStats(db, "employees_qe"),
      QE_esc: await collectionStats(db, "enxcol_.employees_qe.esc"),
      QE_ecoc: await collectionStats(db, "enxcol_.employees_qe.ecoc")
    };
    storage.QE_total = {
      dataSizeBytes: storage.QE.dataSizeBytes + storage.QE_esc.dataSizeBytes + storage.QE_ecoc.dataSizeBytes,
      totalIndexSizeBytes: storage.QE.totalIndexSizeBytes + storage.QE_esc.totalIndexSizeBytes + storage.QE_ecoc.totalIndexSizeBytes
    };
    output.storage = storage;

    // snapshot leakage (attacker with a copy of the data, no keys)
    const qeRaw = await db.collection("employees_qe").find({}, { projection: { salary: 1, citizenId: 1, __safeContent__: 1 } }).sort({ _id: 1 }).toArray();
    const truth = documents.map((d) => d.salary);
    const tags = new Set(qeRaw.flatMap((d) => (d.__safeContent__ ?? []).map((t) => Buffer.from(t.buffer).toString("base64"))));
    output.leakage = {
      salaryFrequencyAttackExactAux: frequencyAttack(qeRaw.map((d) => d.salary), truth, truth),
      distinctCitizenIdCiphertexts: new Set(qeRaw.map((d) => Buffer.from(d.citizenId.buffer).toString("base64"))).size,
      safeContentTagsPerDocument: round(mean(qeRaw.map((d) => d.__safeContent__?.length ?? 0)), 1),
      distinctSafeContentTags: tags.size
    };
    console.log("leakage", JSON.stringify(output.leakage));

    // ---------------- Part C: write concern
    const wc = {};
    const order = [["w1", { w: 1 }], ["majority", { w: "majority" }]];
    for (const [name, writeConcern] of order) {
      wc[name] = await measure(REPS, INSERTS, async (rep, i) => {
        await db.collection("wc_probe").insertOne({ rep, i, name, payload: "x".repeat(200) }, { writeConcern });
      }, 20);
      console.log("writeConcern", name, wc[name]);
    }
    await db.collection("wc_probe").drop().catch(() => {});
    output.writeConcern = wc;

    // ---------------- Part A (needs the QE collection to exist)
    await sleep(1500);
    output.security = await replicaSetSecurity("employees_qe");

    await mkdir(outputDir, { recursive: true });
    await writeFile(path.join(outputDir, "replica-qe.json"), `${JSON.stringify(output, null, 2)}\n`, "utf8");
    console.log(`RS security: ${output.security.filter((r) => r.status === "PASS").length}/${output.security.length} PASS`);
    return output;
  } finally {
    await encClient.close().catch(() => {});
    await plain.close().catch(() => {});
    if (!process.argv.includes("--keep")) stopReplicaSet();
  }
}

if (path.resolve(process.argv[1] ?? "") === fileURLToPath(import.meta.url)) {
  runReplicaQe().catch((error) => {
    console.error(error);
    process.exitCode = 1;
  });
}
