// Re-analysis of the original 800-run benchmark (no new measurement): RBAC step C2/C1 on the
// 8 workload/concurrency combinations that the RCBD experiment also measures.
// For each combination: per-run p50 (or per-run mean) latency, then the median (or mean) over the
// 10 repetitions of each configuration, then the relative change C2/C1 - 1. The layer estimate is
// the median of the 8 changes. Output: benchmark/extension/reanalysis/rbac-8-workloads.json
import { readFileSync, readdirSync } from "node:fs";
import { mkdir, writeFile } from "node:fs/promises";
import path from "node:path";
import { fileURLToPath } from "node:url";

const benchmarkDir = path.resolve(path.dirname(fileURLToPath(import.meta.url)), "..", "..");
const rawDir = path.join(benchmarkDir, "raw");
const combos = [["W1", 1], ["W2", 1], ["W3", 1], ["W5", 1], ["W7", 1], ["W8", 10], ["W9", 10], ["W10", 1]];

const median = (values) => {
  const sorted = [...values].sort((a, b) => a - b);
  const middle = Math.floor(sorted.length / 2);
  return sorted.length % 2 ? sorted[middle] : (sorted[middle - 1] + sorted[middle]) / 2;
};
const mean = (values) => values.reduce((sum, value) => sum + value, 0) / values.length;

function runs(config, workloadId, concurrency) {
  const dir = path.join(rawDir, config);
  return readdirSync(dir)
    .filter((name) => name.startsWith(`${workloadId}-${concurrency}c-run-`))
    .map((name) => JSON.parse(readFileSync(path.join(dir, name), "utf8")))
    .filter((record) => !record.warmup)
    .map((record) => record.latenciesMs.filter(Number.isFinite));
}

const methods = {
  p50: { perRun: median, overRuns: median, description: "per-run p50 latency, median over 10 repetitions" },
  mean: { perRun: mean, overRuns: mean, description: "per-run mean latency, mean over 10 repetitions" }
};

const result = { generatedAt: new Date().toISOString(), source: "benchmark/raw/C1, benchmark/raw/C2 (800-run benchmark of 22/08/2026)", comparison: "C2/C1 (least-privilege RBAC)", combinations: combos.map(([w, c]) => `${w}c${c}`), methods: {} };
for (const [name, method] of Object.entries(methods)) {
  const rows = combos.map(([workloadId, concurrency]) => {
    const base = runs("C1", workloadId, concurrency);
    const treatment = runs("C2", workloadId, concurrency);
    const a = method.overRuns(base.map(method.perRun));
    const b = method.overRuns(treatment.map(method.perRun));
    return { workload: `${workloadId}c${concurrency}`, repetitions: [base.length, treatment.length], c1Ms: a, c2Ms: b, changePercent: 100 * (b / a - 1) };
  });
  result.methods[name] = { description: method.description, rows, medianChangePercent: median(rows.map((row) => row.changePercent)) };
  console.log(`${name}: median C2/C1 change over 8 combinations = ${result.methods[name].medianChangePercent.toFixed(6)}%`);
}

const outputDir = path.join(benchmarkDir, "extension", "reanalysis");
await mkdir(outputDir, { recursive: true });
await writeFile(path.join(outputDir, "rbac-8-workloads.json"), `${JSON.stringify(result, null, 2)}\n`, "utf8");
