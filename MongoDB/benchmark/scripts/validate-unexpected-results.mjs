import { mkdir, writeFile } from "node:fs/promises";
import path from "node:path";
import { MongoClient } from "mongodb";
import { connectionSettings, rootDir } from "../../scripts/lib/config.mjs";
import { createClientEncryption, getDataKeyId } from "../../scripts/lib/encryption.mjs";
import { startConfig } from "../../scripts/lab.mjs";
import { seedDatabase } from "../../scripts/seed/seed.mjs";
import { mean, round, summarizeLatency } from "./lib/statistics.mjs";
import { executeWorkload } from "./lib/workloads.mjs";

const validationOrder = ["C4", "C3"];
const specifications = [
  { workloadId: "W3", workload: "READ_BY_INDEX", concurrency: 1 },
  { workloadId: "W6", workload: "DELETE", concurrency: 1 },
  { workloadId: "W8", workload: "CONCURRENT_READ", concurrency: 1 }
];

function aggregateRuns(config, specification, runs) {
  const latencies = runs.flatMap((run) => run.latenciesMs);
  const runMeans = runs.map((run) => mean(run.latenciesMs));
  const latency = summarizeLatency(latencies, runMeans);
  const totalOperations = latencies.length;
  const totalDurationMs = runs.reduce((sum, run) => sum + run.totalDurationMs, 0);
  return {
    config,
    workloadId: specification.workloadId,
    workload: specification.workload,
    concurrency: specification.concurrency,
    repetitions: runs.length,
    totalOperations,
    totalDurationMs: round(totalDurationMs),
    throughputOpsPerSecond: round(totalOperations / (totalDurationMs / 1000)),
    ...Object.fromEntries(Object.entries(latency).map(([key, value]) => [key, round(value)])),
    errorCount: runs.reduce((sum, run) => sum + run.errors.length, 0),
    runMeanLatenciesMs: runMeans.map((value) => round(value)),
    runs
  };
}

function intervalsOverlap(left, right) {
  const leftLow = left.averageLatencyMs - left.confidenceInterval95Ms;
  const leftHigh = left.averageLatencyMs + left.confidenceInterval95Ms;
  const rightLow = right.averageLatencyMs - right.confidenceInterval95Ms;
  const rightHigh = right.averageLatencyMs + right.confidenceInterval95Ms;
  return leftLow <= rightHigh && rightLow <= leftHigh;
}

export async function validateUnexpectedResults() {
  const repetitions = Number(process.env.VALIDATION_REPETITIONS ?? 10);
  const operations = Number(process.env.VALIDATION_OPERATIONS ?? 1000);
  const warmupOperations = Number(process.env.BENCHMARK_WARMUP_OPERATIONS ?? 200);
  const datasetSize = Number(process.env.DATASET_SIZE ?? 10_000);
  const groups = [];

  for (const config of validationOrder) {
    startConfig(config, { fresh: true });
    await seedDatabase(config, { size: datasetSize });
    const settings = connectionSettings(config, "app", { maxPoolSize: 20 });
    const client = new MongoClient(settings.uri, settings.options);
    try {
      await client.connect();
      let encryption;
      if (config === "C4") {
        encryption = { clientEncryption: createClientEncryption(client), keyId: await getDataKeyId(client) };
      }
      const context = { config, database: client.db("secure_hr_db"), datasetSize, encryption };
      for (const specification of specifications) {
        await executeWorkload(specification, context, {
          operations: Math.min(warmupOperations, operations),
          aggregationOperations: 1,
          repetition: 0,
          warmup: true
        });
        const runs = [];
        for (let repetition = 1; repetition <= repetitions; repetition += 1) {
          const result = await executeWorkload(specification, context, {
            operations,
            aggregationOperations: 1,
            repetition,
            warmup: false
          });
          runs.push({
            repetition,
            totalDurationMs: round(result.totalDurationMs),
            latenciesMs: result.latenciesMs.map((value) => round(value)),
            errors: result.errors
          });
          console.log(`validation ${config} ${specification.workloadId} run=${repetition}: ${result.totalDurationMs.toFixed(2)} ms, errors=${result.errors.length}`);
        }
        groups.push(aggregateRuns(config, specification, runs));
      }
    } finally {
      await client.close();
    }
  }

  const comparisons = specifications.map((specification) => {
    const c3 = groups.find((group) => group.config === "C3" && group.workloadId === specification.workloadId);
    const c4 = groups.find((group) => group.config === "C4" && group.workloadId === specification.workloadId);
    return {
      workloadId: specification.workloadId,
      c3AverageLatencyMs: c3.averageLatencyMs,
      c4AverageLatencyMs: c4.averageLatencyMs,
      c4VsC3LatencyPercent: round(((c4.averageLatencyMs - c3.averageLatencyMs) / c3.averageLatencyMs) * 100),
      c3ConfidenceInterval95Ms: c3.confidenceInterval95Ms,
      c4ConfidenceInterval95Ms: c4.confidenceInterval95Ms,
      confidenceIntervalsOverlap: intervalsOverlap(c3, c4)
    };
  });
  const output = {
    generatedAt: new Date().toISOString(),
    purpose: "Reverse-order C4-to-C3 validation of negative C4-vs-C3 overhead observed in the main benchmark.",
    methodology: { validationOrder, repetitions, operationsPerRun: operations, warmupOperations, datasetSize, resourceMetrics: "Not sampled to avoid docker-stats measurement interference; the main benchmark contains resource samples." },
    comparisons,
    groups
  };
  const outputDir = path.join(rootDir, "benchmark", "evidence", "validation");
  await mkdir(outputDir, { recursive: true });
  const outputPath = path.join(outputDir, "c4-vs-c3-negative-overhead-validation.json");
  await writeFile(outputPath, `${JSON.stringify(output)}\n`, "utf8");
  console.log(JSON.stringify(comparisons, null, 2));
  return output;
}

validateUnexpectedResults().catch((error) => {
  console.error(error);
  process.exitCode = 1;
});
