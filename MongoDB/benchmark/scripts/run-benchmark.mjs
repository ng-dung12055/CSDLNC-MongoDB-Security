import { mkdir, writeFile } from "node:fs/promises";
import { fileURLToPath } from "node:url";
import path from "node:path";
import { MongoClient } from "mongodb";
import { connectionSettings, containerName, normalizeConfig, rootDir, usesEncryption } from "../../scripts/lib/config.mjs";
import { createClientEncryption, getDataKeyId } from "../../scripts/lib/encryption.mjs";
import { executeWorkload, workloadSpecifications } from "./lib/workloads.mjs";
import { startResourceSampler } from "./lib/resource-sampler.mjs";

function deterministicShuffle(items, seed) {
  const output = [...items];
  let state = seed >>> 0;
  const random = () => {
    state = (Math.imul(state, 1664525) + 1013904223) >>> 0;
    return state / 4294967296;
  };
  for (let index = output.length - 1; index > 0; index -= 1) {
    const swap = Math.floor(random() * (index + 1));
    [output[index], output[swap]] = [output[swap], output[index]];
  }
  return output;
}

export async function runBenchmark(configInput, overrides = {}) {
  const config = normalizeConfig(configInput);
  const repetitions = Number(overrides.repetitions ?? process.env.BENCHMARK_REPETITIONS ?? 10);
  const operations = Number(overrides.operations ?? process.env.BENCHMARK_OPERATIONS ?? 1000);
  const warmupOperations = Number(overrides.warmupOperations ?? process.env.BENCHMARK_WARMUP_OPERATIONS ?? 200);
  const aggregationOperations = Number(overrides.aggregationOperations ?? process.env.BENCHMARK_AGGREGATION_OPERATIONS ?? 20);
  const datasetSize = Number(overrides.datasetSize ?? process.env.DATASET_SIZE ?? 10_000);
  const concurrencyLevels = String(overrides.concurrencyLevels ?? process.env.BENCHMARK_CONCURRENCY_LEVELS ?? "1,5,10,20")
    .split(",").map(Number).filter((value) => Number.isInteger(value) && value > 0);
  const sampleIntervalMs = Number(overrides.sampleIntervalMs ?? process.env.RESOURCE_SAMPLE_INTERVAL_MS ?? 500);
  const settings = connectionSettings(config, "app", { maxPoolSize: Math.max(20, ...concurrencyLevels) });
  const client = new MongoClient(settings.uri, settings.options);
  const outputDir = overrides.outputDir ?? path.join(rootDir, "benchmark", "raw", config);
  await mkdir(outputDir, { recursive: true });

  try {
    await client.connect();
    const database = client.db("secure_hr_db");
    const actualCount = await database.collection("employees").countDocuments({ benchmarkDocument: { $ne: true } });
    if (actualCount !== datasetSize) throw new Error(`Dataset mismatch: expected ${datasetSize}, found ${actualCount}. Rerun the seed step.`);

    let encryption;
    if (usesEncryption(config)) {
      encryption = { clientEncryption: createClientEncryption(client), keyId: await getDataKeyId(client) };
    }

    const context = { config, database, datasetSize, encryption };
    const baseSpecs = workloadSpecifications(concurrencyLevels);

    for (const specification of baseSpecs) {
      await executeWorkload(specification, context, {
        operations: Math.min(warmupOperations, operations),
        aggregationOperations: Math.min(3, aggregationOperations),
        repetition: 0,
        warmup: true
      });
    }

    for (let repetition = 1; repetition <= repetitions; repetition += 1) {
      const orderedSpecs = deterministicShuffle(baseSpecs, Number(process.env.DATASET_SEED ?? 20_260_822) + repetition);
      for (const specification of orderedSpecs) {
        const sampler = await startResourceSampler(containerName(config), sampleIntervalMs);
        const startedAt = new Date().toISOString();
        const result = await executeWorkload(specification, context, {
          operations,
          aggregationOperations,
          repetition,
          warmup: false
        });
        const endedAt = new Date().toISOString();
        const resources = await sampler.stop();
        const measurementSamples = resources.samples.filter((sample) => {
          const timestamp = Date.parse(sample.timestamp);
          return timestamp >= result.measurementStartedAtEpochMs && timestamp <= result.measurementEndedAtEpochMs;
        });
        const record = {
          schemaVersion: 1,
          config,
          workloadId: specification.workloadId,
          workload: specification.workload,
          concurrency: specification.concurrency,
          repetition,
          warmup: false,
          startedAt,
          endedAt,
          datasetSize,
          totalOperations: result.latenciesMs.length,
          totalDurationMs: result.totalDurationMs,
          measurementStartedAt: new Date(result.measurementStartedAtEpochMs).toISOString(),
          measurementEndedAt: new Date(result.measurementEndedAtEpochMs).toISOString(),
          latenciesMs: result.latenciesMs,
          errors: result.errors,
          resourceSampleIntervalMs: sampleIntervalMs,
          resourceSamples: measurementSamples.length ? measurementSamples : resources.samples,
          resourceSamplingErrors: measurementSamples.length
            ? resources.errors
            : [...resources.errors, { timestamp: endedAt, message: "No docker stats sample completed inside the exact measurement window; retained the nearest sample." }]
        };
        const filename = `${specification.workloadId}-${specification.concurrency}c-run-${String(repetition).padStart(2, "0")}.json`;
        await writeFile(path.join(outputDir, filename), `${JSON.stringify(record)}\n`, "utf8");
        console.log(`${config} ${specification.workloadId} c=${specification.concurrency} run=${repetition}: ${record.totalOperations} ops, ${record.totalDurationMs.toFixed(2)} ms, errors=${record.errors.length}`);
      }
    }
  } finally {
    await client.close();
  }
}

if (path.resolve(process.argv[1] ?? "") === fileURLToPath(import.meta.url)) {
  runBenchmark(process.argv[2] ?? "C0").catch((error) => {
    console.error(error);
    process.exitCode = 1;
  });
}
