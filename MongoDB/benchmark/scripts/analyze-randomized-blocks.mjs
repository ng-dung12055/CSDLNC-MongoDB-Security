/**
 * Analysis of the RCBD replication (benchmark/extension/rcbd/raw).
 *
 * For every workload and every adjacent configuration pair the experimental unit is
 * the block. Because both configurations ran inside the same block in random order,
 * block-level drift cancels.
 *
 * Primary (robust; chosen after host interference was observed in 2 of 120 runs):
 *   r_b = p50(treatment, b) / p50(baseline, b) - 1, estimate = median_b(r_b) with a
 *   percentile bootstrap CI over blocks, exact Wilcoxon signed-rank on r_b, Holm.
 * Sensitivity: paired t-test on per-block mean latency (sensitive to stalls).
 * Interference runs (p50 > 3x the cross-block median of the same configuration and
 * workload) are reported in integrity.interference, never removed.
 */
import { readdir, readFile, writeFile } from "node:fs/promises";
import { fileURLToPath } from "node:url";
import path from "node:path";
import { rootDir } from "../../scripts/lib/config.mjs";
import { mean, percentile, round } from "./lib/statistics.mjs";
import { bootstrapCi, holmAdjust, median, pairedTTest, signTest, wilcoxonSignedRank } from "./lib/inferential.mjs";

const INTERFERENCE_FACTOR = 3;

const extensionRoot = path.join(rootDir, "benchmark", "extension", "rcbd");
const PAIRS = [
  { baseline: "C0", treatment: "C1", layer: "Authentication / access control" },
  { baseline: "C1", treatment: "C2", layer: "Least-privilege RBAC" },
  { baseline: "C2", treatment: "C3", layer: "TLS (requireTLS)" },
  { baseline: "C3", treatment: "C4", layer: "Explicit CSFLE" },
  { baseline: "C4", treatment: "C5", layer: "Hardening C5 ($jsonSchema, view, JS off)" },
  { baseline: "C0", treatment: "C4", layer: "Tổng C4 so với C0" }
];

function csvValue(value) {
  if (value === null || value === undefined) return "";
  const text = String(value);
  return /[",\r\n]/.test(text) ? `"${text.replaceAll('"', '""')}"` : text;
}

function toCsv(rows) {
  const headers = Object.keys(rows[0]);
  return `${headers.join(",")}\n${rows.map((row) => headers.map((header) => csvValue(row[header])).join(",")).join("\n")}\n`;
}

export async function analyzeRandomizedBlocks() {
  const rawDir = path.join(extensionRoot, "raw");
  const records = [];
  for (const name of (await readdir(rawDir)).filter((file) => file.endsWith(".json"))) records.push(JSON.parse(await readFile(path.join(rawDir, name), "utf8")));
  const design = JSON.parse(await readFile(path.join(extensionRoot, "design.json"), "utf8"));
  const blocks = [...new Set(records.map((record) => record.block))].sort((a, b) => a - b);
  const configs = [...new Set(records.map((record) => record.config))].sort();
  const workloads = design.workloads;
  const errors = records.reduce((sum, record) => sum + record.workloads.reduce((s, w) => s + w.errors.length, 0), 0);
  const checksums = new Set(records.map((record) => record.datasetSha256));

  // cell[config][workloadKey][block] = { mean, p95, throughput }
  const cell = {};
  for (const record of records) {
    for (const workload of record.workloads) {
      const key = `${workload.workloadId}c${workload.concurrency}`;
      const sorted = [...workload.latenciesMs].sort((a, b) => a - b);
      ((cell[record.config] ??= {})[key] ??= {})[record.block] = {
        mean: mean(workload.latenciesMs),
        p50: percentile(sorted, 0.5),
        p95: percentile(sorted, 0.95),
        p99: percentile(sorted, 0.99),
        throughput: workload.totalOperations / (workload.totalDurationMs / 1000)
      };
    }
  }

  // Host-interference detector (reported only).
  const interference = [];
  for (const config of configs) {
    for (const spec of workloads) {
      const key = `${spec.workloadId}c${spec.concurrency}`;
      const typical = median(blocks.map((block) => cell[config][key][block].p50));
      for (const block of blocks) {
        const value = cell[config][key][block].p50;
        if (value > INTERFERENCE_FACTOR * typical) interference.push({ block, config, workload: key, p50Ms: round(value), typicalP50Ms: round(typical), factor: round(value / typical, 2) });
      }
    }
  }

  const descriptive = [];
  for (const config of configs) {
    for (const spec of workloads) {
      const key = `${spec.workloadId}c${spec.concurrency}`;
      const values = blocks.map((block) => cell[config][key][block]);
      descriptive.push({
        config,
        workload: key,
        blocks: values.length,
        meanLatencyMs: round(mean(values.map((v) => v.mean))),
        medianP50LatencyMs: round(median(values.map((v) => v.p50))),
        p95LatencyMs: round(mean(values.map((v) => v.p95))),
        p99LatencyMs: round(mean(values.map((v) => v.p99))),
        throughputOpsPerSecond: round(mean(values.map((v) => v.throughput)), 2)
      });
    }
  }

  const tests = [];
  for (const pair of PAIRS) {
    if (!configs.includes(pair.baseline) || !configs.includes(pair.treatment)) continue;
    for (const spec of workloads) {
      const key = `${spec.workloadId}c${spec.concurrency}`;
      const a = blocks.map((block) => cell[pair.baseline][key][block].mean);
      const b = blocks.map((block) => cell[pair.treatment][key][block].mean);
      const paired = pairedTTest(a, b);
      const base = mean(a);
      const a50 = blocks.map((block) => cell[pair.baseline][key][block].p50);
      const b50 = blocks.map((block) => cell[pair.treatment][key][block].p50);
      const relative = blocks.map((_, index) => 100 * (b50[index] - a50[index]) / a50[index]);
      const wilcoxon = wilcoxonSignedRank(relative);
      const robust = bootstrapCi(relative, { seed: 20261127 + tests.length });
      const logRatios = blocks.map((_, index) => Math.log(b50[index] / a50[index]));
      const meanLog = mean(logRatios);
      const sdLog = Math.sqrt(logRatios.reduce((sum, value) => sum + (value - meanLog) ** 2, 0) / (logRatios.length - 1));
      tests.push({
        comparison: `${pair.treatment}/${pair.baseline}`,
        layer: pair.layer,
        workload: key,
        blocks: a.length,
        baselineP50Ms: round(median(a50)),
        treatmentP50Ms: round(median(b50)),
        latencyChangePercent: round(robust.estimate, 3),
        ci95LowPercent: round(robust.low, 3),
        ci95HighPercent: round(robust.high, 3),
        wilcoxonP: wilcoxon.p,
        blocksWithIncrease: `${relative.filter((value) => value > 0).length}/${relative.length}`,
        effectSizeLogRatio: round(sdLog === 0 ? 0 : meanLog / sdLog, 3),
        sensitivityMeanChangePercent: round(100 * paired.meanDiff / base, 3),
        sensitivityPairedTP: paired.p,
        holmP: null,
        verdict: null,
        includedInHolmFamily: pair.baseline !== "C0" || pair.treatment === "C1"
      });
    }
  }
  const family = tests.filter((test) => test.includedInHolmFamily);
  const adjusted = holmAdjust(family.map((test) => test.wilcoxonP));
  family.forEach((test, index) => { test.holmP = adjusted[index]; });
  for (const test of tests) {
    if (test.holmP === null) test.holmP = Math.min(1, test.wilcoxonP * workloads.length); // C4/C0 summary row: Bonferroni within its own 8 tests
    test.verdict = test.holmP < 0.05 ? (test.latencyChangePercent > 0 ? "Overhead có ý nghĩa" : "Nhanh hơn có ý nghĩa") : "Không khác biệt có ý nghĩa";
    test.sensitivityPairedTP = Number(test.sensitivityPairedTP.toPrecision(4));
    test.wilcoxonP = Number(test.wilcoxonP.toPrecision(4));
    test.holmP = Number(test.holmP.toPrecision(4));
  }

  const layerSummary = PAIRS.filter((pair) => configs.includes(pair.baseline) && configs.includes(pair.treatment)).map((pair, index) => {
    const subset = tests.filter((test) => test.comparison === `${pair.treatment}/${pair.baseline}`);
    const changes = subset.map((test) => test.latencyChangePercent);
    const ci = bootstrapCi(changes, { seed: 20261127 + index });
    const sign = signTest(changes);
    return {
      comparison: `${pair.treatment}/${pair.baseline}`,
      layer: pair.layer,
      workloads: subset.length,
      medianLatencyChangePercent: round(ci.estimate, 3),
      bootstrapCi95: `[${round(ci.low, 2)}; ${round(ci.high, 2)}]`,
      minChangePercent: round(Math.min(...changes), 2),
      maxChangePercent: round(Math.max(...changes), 2),
      significantOverhead: subset.filter((test) => test.verdict === "Overhead có ý nghĩa").length,
      notSignificant: subset.filter((test) => test.verdict === "Không khác biệt có ý nghĩa").length,
      significantFaster: subset.filter((test) => test.verdict === "Nhanh hơn có ý nghĩa").length,
      workloadsWithIncrease: `${sign.positives}/${sign.n}`,
      medianEffectSize: round(median(subset.map((test) => test.effectSizeLogRatio)), 3),
      sensitivityMedianMeanChangePercent: round(median(subset.map((test) => test.sensitivityMeanChangePercent)), 3)
    };
  });

  const output = {
    generatedAt: new Date().toISOString(),
    design: { type: "Randomized Complete Block Design", blocks: blocks.length, configs, workloads: workloads.map((w) => `${w.workloadId}c${w.concurrency}`), operationsPerWorkload: design.operations, aggregationOperations: design.aggregationOperations, startedAt: design.createdAt, completedAt: design.completedAt },
    integrity: { records: records.length, operationErrors: errors, distinctDatasetChecksums: [...checksums], interferenceFactor: INTERFERENCE_FACTOR, interference },
    methodology: {
      unit: "block (each block runs every configuration once in random order on a fresh container)",
      primaryMetric: "per-block median (p50) latency; relative change r_b = p50_t / p50_b - 1",
      primaryEstimate: "median over blocks of r_b, percentile bootstrap 95% CI over blocks (10,000 resamples)",
      primaryTest: "exact Wilcoxon signed-rank on r_b",
      multipleComparisons: `Holm over ${family.length} adjacent-pair tests (C1/C0 ... C5/C4); C4/C0 rows use Bonferroni within 8 workloads`,
      effectSize: "mean(ln ratio) / sd(ln ratio) of per-block p50",
      sensitivity: "paired t-test on per-block mean latency (affected by host stalls)",
      interference: `runs whose p50 exceeds ${INTERFERENCE_FACTOR}x the cross-block median for the same configuration/workload are listed in integrity.interference and kept in the analysis`
    },
    layerSummary,
    descriptive,
    tests
  };
  await writeFile(path.join(extensionRoot, "rcbd-analysis.json"), `${JSON.stringify(output, null, 2)}\n`, "utf8");
  await writeFile(path.join(extensionRoot, "rcbd-tests.csv"), toCsv(tests), "utf8");
  await writeFile(path.join(extensionRoot, "rcbd-descriptive.csv"), toCsv(descriptive), "utf8");
  await writeFile(path.join(extensionRoot, "rcbd-layer-summary.csv"), toCsv(layerSummary), "utf8");
  console.table(layerSummary);
  return output;
}

if (path.resolve(process.argv[1] ?? "") === fileURLToPath(import.meta.url)) {
  analyzeRandomizedBlocks().catch((error) => {
    console.error(error);
    process.exitCode = 1;
  });
}
