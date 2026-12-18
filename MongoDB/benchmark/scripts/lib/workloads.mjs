import { ObjectId } from "mongodb";
import { benchmarkInsertDocument, employeeCode, employeeObjectId, mulberry32 } from "../../../scripts/lib/dataset.mjs";
import { encryptEmployeeFields, encryptValue } from "../../../scripts/lib/encryption.mjs";

function seedFromText(text) {
  let hash = 2166136261;
  for (const character of text) {
    hash ^= character.charCodeAt(0);
    hash = Math.imul(hash, 16777619);
  }
  return hash >>> 0;
}

async function measureOperations(totalOperations, concurrency, operation) {
  const samples = new Array(totalOperations);
  const errors = [];
  let nextIndex = 0;
  const measurementStartedAtEpochMs = Date.now();
  const overallStart = performance.now();

  async function worker() {
    while (true) {
      const operationIndex = nextIndex++;
      if (operationIndex >= totalOperations) return;
      const started = performance.now();
      try {
        await operation(operationIndex);
      } catch (error) {
        errors.push({ operationIndex, message: String(error.message ?? error).slice(0, 500) });
      } finally {
        samples[operationIndex] = performance.now() - started;
      }
    }
  }

  await Promise.all(Array.from({ length: concurrency }, () => worker()));
  const totalDurationMs = performance.now() - overallStart;
  return {
    latenciesMs: samples,
    errors,
    totalDurationMs,
    measurementStartedAtEpochMs,
    measurementEndedAtEpochMs: Date.now()
  };
}

async function makeStoredDocument(context, logical) {
  return context.encryption
    ? encryptEmployeeFields(logical, context.encryption.clientEncryption, context.encryption.keyId)
    : logical;
}

export function workloadSpecifications(concurrencyLevels) {
  return [
    { workloadId: "W1", workload: "INSERT", concurrency: 1 },
    { workloadId: "W2", workload: "READ_BY_ID", concurrency: 1 },
    { workloadId: "W3", workload: "READ_BY_INDEX", concurrency: 1 },
    { workloadId: "W4", workload: "UPDATE_NON_SENSITIVE", concurrency: 1 },
    { workloadId: "W5", workload: "UPDATE_SENSITIVE_FIELD", concurrency: 1 },
    { workloadId: "W6", workload: "DELETE", concurrency: 1 },
    { workloadId: "W7", workload: "AGGREGATION", concurrency: 1 },
    ...concurrencyLevels.map((concurrency) => ({ workloadId: "W8", workload: "CONCURRENT_READ", concurrency })),
    ...concurrencyLevels.map((concurrency) => ({ workloadId: "W9", workload: "CONCURRENT_WRITE", concurrency })),
    { workloadId: "W10", workload: "SENSITIVE_FIELD_ROUNDTRIP", concurrency: 1 }
  ];
}

export async function executeWorkload(specification, context, { operations, aggregationOperations, repetition, warmup = false }) {
  const collection = context.database.collection("employees");
  const total = specification.workloadId === "W7" ? aggregationOperations : operations;
  const random = mulberry32(seedFromText(`${specification.workloadId}-${specification.concurrency}-${repetition}`));
  const randomEmployeeIndex = () => 1 + Math.floor(random() * context.datasetSize);
  const runPrefix = `${warmup ? "WARM" : "BENCH"}-${context.config}-${specification.workloadId}-${specification.concurrency}-${repetition}-${Date.now()}`;

  switch (specification.workloadId) {
    case "W1": {
      const result = await measureOperations(total, 1, async (index) => {
        const logical = benchmarkInsertDocument(index + 1, random, runPrefix);
        await collection.insertOne(await makeStoredDocument(context, logical));
      });
      await collection.deleteMany({ employeeCode: { $regex: `^${runPrefix}` } });
      return result;
    }
    case "W2":
      return measureOperations(total, 1, async () => {
        const document = await collection.findOne({ _id: employeeObjectId(randomEmployeeIndex()) });
        if (!document) throw new Error("Expected employee was not found by _id.");
      });
    case "W3":
      return measureOperations(total, 1, async () => {
        const document = await collection.findOne({ employeeCode: employeeCode(randomEmployeeIndex()) });
        if (!document) throw new Error("Expected employee was not found by employeeCode.");
      });
    case "W4": {
      const result = await measureOperations(total, 1, async (index) => {
        await collection.updateOne(
          { _id: employeeObjectId(randomEmployeeIndex()) },
          { $set: { benchmarkTag: `${runPrefix}-${index}` } }
        );
      });
      await collection.updateMany({ benchmarkTag: { $regex: `^${runPrefix}` } }, { $unset: { benchmarkTag: "" } });
      return result;
    }
    case "W5": {
      const targets = Array.from({ length: total }, () => randomEmployeeIndex());
      const uniqueIds = [...new Set(targets)].map(employeeObjectId);
      const originals = new Map(
        (await collection.find({ _id: { $in: uniqueIds } }, { projection: { salary: 1 } }).toArray())
          .map((document) => [document._id.toHexString(), document.salary])
      );
      const result = await measureOperations(total, 1, async (index) => {
        const target = targets[index];
        const salary = 40_000_000 + (index % 10) * 1_000_000;
        const storedSalary = context.encryption
          ? await encryptValue(context.encryption.clientEncryption, context.encryption.keyId, salary)
          : salary;
        await collection.updateOne({ _id: employeeObjectId(target) }, { $set: { salary: storedSalary } });
      });
      const restoreOperations = [...originals].map(([hexId, salary]) => ({
        updateOne: { filter: { _id: new ObjectId(hexId) }, update: { $set: { salary } } }
      }));
      if (restoreOperations.length) {
        await collection.bulkWrite(restoreOperations, { ordered: false });
      }
      return result;
    }
    case "W6": {
      const prepared = [];
      for (let index = 0; index < total; index += 1) {
        const logical = benchmarkInsertDocument(index + 1, random, runPrefix);
        logical._id = new ObjectId();
        prepared.push(await makeStoredDocument(context, logical));
      }
      if (prepared.length) await collection.insertMany(prepared, { ordered: true });
      const result = await measureOperations(total, 1, (index) => collection.deleteOne({ _id: prepared[index]._id }));
      await collection.deleteMany({ employeeCode: { $regex: `^${runPrefix}` } });
      return result;
    }
    case "W7":
      return measureOperations(total, 1, async () => {
        await collection.aggregate([
          { $group: { _id: "$departmentId", count: { $sum: 1 }, activeCount: { $sum: { $cond: ["$active", 1, 0] } } } },
          { $sort: { _id: 1 } }
        ]).toArray();
      });
    case "W8":
      return measureOperations(total, specification.concurrency, async () => {
        const document = await collection.findOne({ employeeCode: employeeCode(randomEmployeeIndex()) });
        if (!document) throw new Error("Expected employee was not found during concurrent read.");
      });
    case "W9": {
      const result = await measureOperations(total, specification.concurrency, () => collection.updateOne(
        { _id: employeeObjectId(randomEmployeeIndex()) },
        { $inc: { benchmarkCounter: 1 } }
      ));
      await collection.updateMany({ benchmarkCounter: { $exists: true } }, { $unset: { benchmarkCounter: "" } });
      return result;
    }
    case "W10": {
      const result = await measureOperations(total, 1, async (index) => {
        const logical = benchmarkInsertDocument(index + 1, random, runPrefix);
        const stored = await makeStoredDocument(context, logical);
        await collection.insertOne(stored);
        const fetched = await collection.findOne({ _id: stored._id });
        if (!fetched) throw new Error("Sensitive roundtrip document was not found.");
        if (context.encryption) {
          await Promise.all([
            context.encryption.clientEncryption.decrypt(fetched.citizenId),
            context.encryption.clientEncryption.decrypt(fetched.salary),
            context.encryption.clientEncryption.decrypt(fetched.bankAccount)
          ]);
        }
      });
      await collection.deleteMany({ employeeCode: { $regex: `^${runPrefix}` } });
      return result;
    }
    default:
      throw new Error(`Unsupported workload ${specification.workloadId}.`);
  }
}
