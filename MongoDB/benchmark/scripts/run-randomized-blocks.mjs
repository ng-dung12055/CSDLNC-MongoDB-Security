/**
 * Replication with a Randomized Complete Block Design (RCBD).
 *
 * The original benchmark ran configurations in the fixed order C0 -> C4, so any slow
 * drift (thermal state, Docker Desktop VM, background load) is confounded with the
 * configuration effect. Here every block runs *all* configurations once, in a block-
 * specific random permutation, on a fresh container with the same seed dataset.
 * Differences are then analysed *within* blocks (paired tests), which removes
 * block-level drift from the comparison.
 *
 * Usage:  node benchmark/scripts/run-randomized-blocks.mjs [--blocks 10] [--configs C0,C1,...]
 * Output: benchmark/extension/rcbd/raw/Bxx-Cy.json, benchmark/extension/rcbd/design.json
 */
import { mkdir, writeFile } from "node:fs/promises";
import { fileURLToPath } from "node:url";
import path from "node:path";
import { MongoClient } from "mongodb";
import { ALL_CONFIGS, connectionSettings, normalizeConfig, rootDir, usesEncryption } from "../../scripts/lib/config.mjs";
import { createClientEncryption, getDataKeyId } from "../../scripts/lib/encryption.mjs";
import { startConfig, stopAll } from "../../scripts/lab.mjs";
import { seedDatabase } from "../../scripts/seed/seed.mjs";
import { captureEnvironment } from "./capture-environment.mjs";
import { executeWorkload } from "./lib/workloads.mjs";

const extensionRoot = path.join(rootDir, "benchmark", "extension", "rcbd");

export const RCBD_WORKLOADS = [
  { workloadId: "W1", workload: "INSERT", concurrency: 1 },
  { workloadId: "W2", workload: "READ_BY_ID", concurrency: 1 },
  { workloadId: "W3", workload: "READ_BY_INDEX", concurrency: 1 },
  { workloadId: "W5", workload: "UPDATE_SENSITIVE_FIELD", concurrency: 1 },
  { workloadId: "W7", workload: "AGGREGATION", concurrency: 1 },
  { workloadId: "W8", workload: "CONCURRENT_READ", concurrency: 10 },
  { workloadId: "W9", workload: "CONCURRENT_WRITE", concurrency: 10 },
  { workloadId: "W10", workload: "SENSITIVE_FIELD_ROUNDTRIP", concurrency: 1 }
];

function seededShuffle(items, seed) {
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

function argument(name, fallback) {
  const index = process.argv.indexOf(`--${name}`);
  return index >= 0 ? process.argv[index + 1] : fallback;
}

export async function runRandomizedBlocks({
  blocks = 10,
  configs = ALL_CONFIGS,
  operations = 1000,
  aggregationOperations = 20,
  warmupOperations = 200,
  seed = 20261127
} = {}) {
  const rawDir = path.join(extensionRoot, "raw");
  await mkdir(rawDir, { recursive: true });
  const design = { createdAt: new Date().toISOString(), blocks, configs, operations, aggregationOperations, warmupOperations, seed, workloads: RCBD_WORKLOADS, order: [] };
  const environmentCaptured = new Set();

  for (let block = 1; block <= blocks; block += 1) {
    const configOrder = seededShuffle(configs, seed + block * 7919);
    const workloadOrder = seededShuffle(RCBD_WORKLOADS, seed + block * 104729);
    design.order.push({ block, configOrder, workloadOrder: workloadOrder.map((spec) => `${spec.workloadId}c${spec.concurrency}`) });

    for (const [position, config] of configOrder.entries()) {
      startConfig(config, { fresh: true });
      const dataset = await seedDatabase(config, { outputDir: path.join(extensionRoot, "datasets") });
      if (!environmentCaptured.has(config)) {
        await captureEnvironment(config, { outputDir: path.join(extensionRoot, "evidence") });
        environmentCaptured.add(config);
      }
      const settings = connectionSettings(config, "app", { maxPoolSize: 20 });
      const client = new MongoClient(settings.uri, settings.options);
      try {
        await client.connect();
        const database = client.db("secure_hr_db");
        const encryption = usesEncryption(config)
          ? { clientEncryption: createClientEncryption(client), keyId: await getDataKeyId(client) }
          : undefined;
        const context = { config, database, datasetSize: dataset.employeeCount, encryption };
        for (const specification of workloadOrder) {
          await executeWorkload(specification, context, { operations: Math.min(warmupOperations, operations), aggregationOperations: 3, repetition: 0, warmup: true });
        }
        const workloads = [];
        for (const specification of workloadOrder) {
          const result = await executeWorkload(specification, context, { operations, aggregationOperations, repetition: block, warmup: false });
          workloads.push({
            workloadId: specification.workloadId,
            workload: specification.workload,
            concurrency: specification.concurrency,
            totalOperations: result.latenciesMs.length,
            totalDurationMs: result.totalDurationMs,
            errors: result.errors,
            latenciesMs: result.latenciesMs.map((value) => Number(value.toFixed(4)))
          });
        }
        const record = { schemaVersion: 1, design: "RCBD", block, positionInBlock: position + 1, config, datasetSha256: dataset.logicalDatasetSha256, startedAt: new Date().toISOString(), workloads };
        await writeFile(path.join(rawDir, `B${String(block).padStart(2, "0")}-${config}.json`), `${JSON.stringify(record)}\n`, "utf8");
        const summary = workloads.map((w) => `${w.workloadId}:${(w.totalDurationMs / w.totalOperations).toFixed(3)}`).join(" ");
        console.log(`block ${block} pos ${position + 1} ${config} ${summary}`);
      } finally {
        await client.close();
      }
    }
  }
  stopAll({ volumes: true });
  design.completedAt = new Date().toISOString();
  await writeFile(path.join(extensionRoot, "design.json"), `${JSON.stringify(design, null, 2)}\n`, "utf8");
  return design;
}

if (path.resolve(process.argv[1] ?? "") === fileURLToPath(import.meta.url)) {
  const configs = String(argument("configs", ALL_CONFIGS.join(","))).split(",").map(normalizeConfig);
  runRandomizedBlocks({ blocks: Number(argument("blocks", 10)), configs }).catch((error) => {
    console.error(error);
    process.exitCode = 1;
  });
}
