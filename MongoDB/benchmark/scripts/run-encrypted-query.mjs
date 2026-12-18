/**
 * Encrypted-field query, storage and leakage experiment (extension E2).
 *
 * C4 uses *randomized* explicit CSFLE, which is semantically secure but makes
 * equality lookups on citizenId impossible on the server. This experiment measures
 * the practical alternatives on the same C4 server (auth + TLS identical for all
 * variants, so only the field-protection strategy differs):
 *
 *   P  plaintext citizenId/salary/bankAccount, index on citizenId     (C3 baseline)
 *   D  deterministic CSFLE on the three fields, index on ciphertext   (equality-capable)
 *   R  randomized CSFLE (current C4 design); lookup = client-side scan + decrypt
 *   H  randomized CSFLE + HMAC-SHA-256 blind index on citizenId (index on the tag)
 *
 * It also quantifies the price of D: a frequency-analysis attack on deterministic
 * salary ciphertexts (Naveed, Kamara & Wright, CCS 2015) with exact and with
 * independent auxiliary data.
 *
 * Usage:  node benchmark/scripts/run-encrypted-query.mjs   (starts C4 fresh)
 * Output: benchmark/extension/encrypted-query/encrypted-query.{json,csv}
 */
import { createHmac, randomBytes } from "node:crypto";
import { mkdir, writeFile } from "node:fs/promises";
import { fileURLToPath } from "node:url";
import path from "node:path";
import { Binary, MongoClient } from "mongodb";
import { connectionSettings, rootDir } from "../../scripts/lib/config.mjs";
import { createEmployee, mulberry32 } from "../../scripts/lib/dataset.mjs";
import { ensureDataKey } from "../../scripts/lib/encryption.mjs";
import { startConfig, stopConfig } from "../../scripts/lab.mjs";
import { seedDatabase } from "../../scripts/seed/seed.mjs";
import { mean, percentile, round } from "./lib/statistics.mjs";
import { tConfidenceHalfWidth } from "./lib/inferential.mjs";

const outputDir = path.join(rootDir, "benchmark", "extension", "encrypted-query");
const DETERMINISTIC = "AEAD_AES_256_CBC_HMAC_SHA_512-Deterministic";
const RANDOM = "AEAD_AES_256_CBC_HMAC_SHA_512-Random";
const SIZE = Number(process.env.DATASET_SIZE ?? 10_000);
const SEED = Number(process.env.DATASET_SEED ?? 20_260_822);
const REPETITIONS = 5;
const LOOKUPS = 1000;
const SCAN_LOOKUPS = 5;

function summarize(samples) {
  const sorted = [...samples].sort((a, b) => a - b);
  return { operations: samples.length, meanMs: round(mean(samples)), p50Ms: round(percentile(sorted, 0.5)), p95Ms: round(percentile(sorted, 0.95)), p99Ms: round(percentile(sorted, 0.99)) };
}

async function buildVariant(db, name, documents, transform, indexKey) {
  const collection = db.collection(`eq_${name}`);
  await collection.drop().catch(() => {});
  const stored = [];
  for (const document of documents) stored.push(await transform(document));
  for (let start = 0; start < stored.length; start += 1000) await collection.insertMany(stored.slice(start, start + 1000), { ordered: true });
  if (indexKey) await collection.createIndex(indexKey, { name: `ix_${Object.keys(indexKey)[0]}` });
  await db.command({ fsync: 1 }).catch(() => {});
  const [stats] = await collection.aggregate([{ $collStats: { storageStats: {} } }]).toArray();
  return {
    collection,
    storage: {
      documents: stats.storageStats.count,
      avgObjSizeBytes: stats.storageStats.avgObjSize,
      dataSizeBytes: stats.storageStats.size,
      storageSizeBytes: stats.storageStats.storageSize,
      totalIndexSizeBytes: stats.storageStats.totalIndexSize
    }
  };
}

/** Rank-matching frequency attack: map ciphertext classes to plaintexts by frequency order. */
export function frequencyAttack(storedValues, truthValues, auxiliaryValues) {
  const keyOf = (value) => (value instanceof Binary ? Buffer.from(value.buffer).toString("base64") : String(value));
  const histogram = (values, key = String) => {
    const map = new Map();
    for (const value of values) map.set(key(value), (map.get(key(value)) ?? 0) + 1);
    return [...map.entries()].sort((a, b) => b[1] - a[1]);
  };
  const cipherClasses = histogram(storedValues, keyOf);
  const auxiliary = histogram(auxiliaryValues);
  const guess = new Map(cipherClasses.map(([cipher], rank) => [cipher, auxiliary[rank]?.[0]]));
  let correct = 0;
  storedValues.forEach((value, index) => { if (guess.get(keyOf(value)) === String(truthValues[index])) correct += 1; });
  const mostCommonShare = auxiliary[0][1] / auxiliaryValues.length;
  return {
    distinctStoredValues: cipherClasses.length,
    distinctPlaintextValues: new Set(truthValues.map(String)).size,
    recoveredRecords: correct,
    recoveryRatePercent: round(100 * correct / storedValues.length, 2),
    blindGuessBaselinePercent: round(100 * mostCommonShare, 2)
  };
}

export async function runEncryptedQueryExperiment() {
  startConfig("C4", { fresh: true });
  await seedDatabase("C4", { outputDir: path.join(outputDir, "datasets") });
  // Root identity for every variant: the new lab collections are outside the
  // least-privilege application role. TLS and authentication cost is identical
  // across variants, so the comparison isolates the field-protection strategy.
  const settings = connectionSettings("C4", "root", { maxPoolSize: 10 });
  const client = new MongoClient(settings.uri, settings.options);
  const blindKey = randomBytes(32);
  const tag = (value) => createHmac("sha256", blindKey).update(String(value)).digest("base64");
  try {
    await client.connect();
    const { clientEncryption, keyId } = await ensureDataKey(client);
    const enc = (value, algorithm) => clientEncryption.encrypt(value, { keyId, algorithm });
    const db = client.db("crypto_lab");
    await db.dropDatabase();

    const random = mulberry32(SEED);
    const documents = Array.from({ length: SIZE }, (_, index) => createEmployee(index + 1, random));
    const auxRandom = mulberry32(SEED + 1);
    const independentAuxiliary = Array.from({ length: SIZE }, (_, index) => createEmployee(index + 1, auxRandom).salary);

    console.log("building variants P, D, R, H ...");
    const variants = {
      P: await buildVariant(db, "P", documents, async (d) => d, { citizenId: 1 }),
      D: await buildVariant(db, "D", documents, async (d) => ({ ...d, citizenId: await enc(d.citizenId, DETERMINISTIC), salary: await enc(d.salary, DETERMINISTIC), bankAccount: await enc(d.bankAccount, DETERMINISTIC) }), { citizenId: 1 }),
      R: await buildVariant(db, "R", documents, async (d) => ({ ...d, citizenId: await enc(d.citizenId, RANDOM), salary: await enc(d.salary, RANDOM), bankAccount: await enc(d.bankAccount, RANDOM) }), null),
      H: await buildVariant(db, "H", documents, async (d) => ({ ...d, citizenIdTag: tag(d.citizenId), citizenId: await enc(d.citizenId, RANDOM), salary: await enc(d.salary, RANDOM), bankAccount: await enc(d.bankAccount, RANDOM) }), { citizenIdTag: 1 })
    };

    const lookupFns = {
      P: async (cid) => variants.P.collection.findOne({ citizenId: cid }),
      D: async (cid) => {
        const found = await variants.D.collection.findOne({ citizenId: await enc(cid, DETERMINISTIC) });
        return found && { ...found, citizenId: await clientEncryption.decrypt(found.citizenId) };
      },
      H: async (cid) => {
        const found = await variants.H.collection.findOne({ citizenIdTag: tag(cid) });
        return found && { ...found, citizenId: await clientEncryption.decrypt(found.citizenId) };
      },
      R: async (cid) => {
        const cursor = variants.R.collection.find({}, { projection: { citizenId: 1 } });
        for await (const candidate of cursor) {
          if ((await clientEncryption.decrypt(candidate.citizenId)) === cid) {
            await cursor.close();
            return variants.R.collection.findOne({ _id: candidate._id });
          }
        }
        return null;
      }
    };

    const latency = {};
    const queryPlans = {};
    for (const name of ["P", "D", "H", "R"]) {
      const perRun = [];
      const all = [];
      const count = name === "R" ? SCAN_LOOKUPS : LOOKUPS;
      for (let repetition = 1; repetition <= REPETITIONS; repetition += 1) {
        const pick = mulberry32(SEED + repetition * 31);
        for (let w = 0; w < Math.min(50, count); w += 1) await lookupFns[name](documents[Math.floor(pick() * SIZE)].citizenId);
        const samples = [];
        for (let i = 0; i < count; i += 1) {
          const target = documents[Math.floor(pick() * SIZE)];
          const started = performance.now();
          const found = await lookupFns[name](target.citizenId);
          samples.push(performance.now() - started);
          if (!found || found.employeeCode !== target.employeeCode) throw new Error(`Variant ${name} returned the wrong employee.`);
        }
        perRun.push(mean(samples));
        all.push(...samples);
      }
      latency[name] = { ...summarize(all), repetitions: REPETITIONS, ci95Ms: round(tConfidenceHalfWidth(perRun)) };
      if (name !== "R") {
        const filter = name === "P" ? { citizenId: documents[0].citizenId } : name === "D" ? { citizenId: await enc(documents[0].citizenId, DETERMINISTIC) } : { citizenIdTag: tag(documents[0].citizenId) };
        const plan = await variants[name].collection.find(filter).explain("executionStats");
        queryPlans[name] = { stage: plan.queryPlanner.winningPlan.inputStage?.stage ?? plan.queryPlanner.winningPlan.stage, totalDocsExamined: plan.executionStats.totalDocsExamined, totalKeysExamined: plan.executionStats.totalKeysExamined };
      } else {
        queryPlans.R = { stage: "COLLSCAN (client-side decrypt)", totalDocsExamined: "≈ N/2 trung bình", totalKeysExamined: 0 };
      }
      console.log(name, latency[name]);
    }

    // Leakage: frequency analysis on the salary field as stored by D and by R.
    const truth = documents.map((d) => d.salary);
    const storedSalary = async (name) => (await variants[name].collection.find({}, { projection: { salary: 1, employeeCode: 1 } }).sort({ _id: 1 }).toArray()).map((d) => d.salary);
    const [dSalary, rSalary] = [await storedSalary("D"), await storedSalary("R")];
    const leakage = {
      D: { exactAuxiliary: frequencyAttack(dSalary, truth, truth), independentAuxiliary: frequencyAttack(dSalary, truth, independentAuxiliary) },
      R: { exactAuxiliary: frequencyAttack(rSalary, truth, truth), independentAuxiliary: frequencyAttack(rSalary, truth, independentAuxiliary) },
      citizenIdDeterministicDistinct: new Set((await variants.D.collection.distinct("citizenId")).map((v) => Buffer.from(v.buffer).toString("base64"))).size
    };

    const storage = Object.fromEntries(Object.entries(variants).map(([name, variant]) => [name, variant.storage]));
    const labels = { P: "Plaintext + index", D: "CSFLE deterministic + index", R: "CSFLE randomized (C4), client-side scan", H: "CSFLE randomized + HMAC blind index" };
    const rows = ["P", "D", "H", "R"].map((name) => ({
      variant: name,
      label: labels[name],
      lookups: latency[name].operations,
      meanLatencyMs: latency[name].meanMs,
      ci95Ms: latency[name].ci95Ms,
      p95LatencyMs: latency[name].p95Ms,
      p99LatencyMs: latency[name].p99Ms,
      slowdownVsPlaintext: round(latency[name].meanMs / latency.P.meanMs, 2),
      planStage: queryPlans[name].stage,
      docsExamined: queryPlans[name].totalDocsExamined,
      avgObjSizeBytes: storage[name].avgObjSizeBytes,
      dataSizeBytes: storage[name].dataSizeBytes,
      totalIndexSizeBytes: storage[name].totalIndexSizeBytes,
      dataSizeVsPlaintextPercent: round(100 * (storage[name].dataSizeBytes - storage.P.dataSizeBytes) / storage.P.dataSizeBytes, 2)
    }));
    const output = {
      generatedAt: new Date().toISOString(),
      server: "C4 (SCRAM-SHA-256 + requireTLS), root identity for all variants",
      datasetSize: SIZE,
      repetitions: REPETITIONS,
      lookupsPerRepetition: { P: LOOKUPS, D: LOOKUPS, H: LOOKUPS, R: SCAN_LOOKUPS },
      rows,
      queryPlans,
      storage,
      leakage,
      notes: [
        "D (deterministic) enables server-side equality and index use but maps equal plaintexts to equal ciphertexts.",
        "H keeps randomized ciphertext for storage; the HMAC tag leaks equality only for the indexed field and needs a separately managed secret.",
        "R is the C4 design: no server-side predicate on the field, so lookups require scanning and decrypting on the client."
      ]
    };
    await mkdir(outputDir, { recursive: true });
    await writeFile(path.join(outputDir, "encrypted-query.json"), `${JSON.stringify(output, null, 2)}\n`, "utf8");
    const headers = Object.keys(rows[0]);
    await writeFile(path.join(outputDir, "encrypted-query.csv"), `${headers.join(",")}\n${rows.map((row) => headers.map((h) => JSON.stringify(row[h] ?? "")).join(",")).join("\n")}\n`, "utf8");
    console.table(rows);
    console.log(JSON.stringify(leakage, null, 2));
    await db.dropDatabase();
    return output;
  } finally {
    await client.close();
    stopConfig("C4", { volumes: true });
  }
}

if (path.resolve(process.argv[1] ?? "") === fileURLToPath(import.meta.url)) {
  runEncryptedQueryExperiment().catch((error) => {
    console.error(error);
    process.exitCode = 1;
  });
}
