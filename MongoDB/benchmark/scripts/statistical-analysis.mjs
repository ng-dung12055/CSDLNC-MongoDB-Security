/**
 * Inferential re-analysis of the ORIGINAL 800 raw runs (benchmark/raw/C0-C4).
 *
 * The descriptive summary compares average latencies and reports the median of
 * percentage changes. That cannot tell a real overhead from run-to-run noise. Here
 * every comparison uses the repetition (n = 10 per group) as the experimental unit:
 *
 *   - Welch's t-test on repetition mean latency (unequal variances), 95% CI of the
 *     difference and of the relative change;
 *   - exact Mann-Whitney U as a distribution-free check, with Cliff's delta;
 *   - Hedges' g effect size;
 *   - Holm-Bonferroni correction over the whole family of 64 incremental tests;
 *   - per security layer: bootstrap 95% CI of the median relative overhead across the
 *     16 workload/concurrency combinations.
 *
 * Output: benchmark/summary/statistical-tests.{json,csv}, statistical-layer-summary.csv
 */
import { readdir, readFile, writeFile } from "node:fs/promises";
import { fileURLToPath } from "node:url";
import path from "node:path";
import { MAIN_CONFIGS, rootDir } from "../../scripts/lib/config.mjs";
import { mean, round } from "./lib/statistics.mjs";
import { bootstrapCi, effectSizeLabel, hedgesG, holmAdjust, mannWhitneyU, median, minimumDetectableEffectPercent, requiredSampleSize, signTest, tConfidenceHalfWidth, welchTTest, wilcoxonSignedRank } from "./lib/inferential.mjs";

const rawRoot = path.join(rootDir, "benchmark", "raw");
const summaryRoot = path.join(rootDir, "benchmark", "summary");
const ALPHA = 0.05;
const LAYERS = [
  { baseline: "C0", treatment: "C1", layer: "Authentication / access control" },
  { baseline: "C1", treatment: "C2", layer: "Least-privilege RBAC" },
  { baseline: "C2", treatment: "C3", layer: "TLS (requireTLS)" },
  { baseline: "C3", treatment: "C4", layer: "Explicit CSFLE" }
];

async function loadRuns() {
  const groups = new Map();
  for (const config of MAIN_CONFIGS) {
    for (const name of (await readdir(path.join(rawRoot, config))).filter((file) => file.endsWith(".json"))) {
      const record = JSON.parse(await readFile(path.join(rawRoot, config, name), "utf8"));
      if (record.warmup) continue;
      const latencies = record.latenciesMs.filter(Number.isFinite);
      const key = `${record.config}|${record.workloadId}|${record.concurrency}`;
      if (!groups.has(key)) groups.set(key, []);
      groups.get(key).push({
        repetition: record.repetition,
        meanLatencyMs: mean(latencies),
        throughputOpsPerSecond: record.totalOperations / (record.totalDurationMs / 1000)
      });
    }
  }
  for (const runs of groups.values()) runs.sort((a, b) => a.repetition - b.repetition);
  return groups;
}

function verdict(adjustedP, relativeChange) {
  if (adjustedP >= ALPHA) return "Không khác biệt có ý nghĩa";
  return relativeChange > 0 ? "Overhead có ý nghĩa" : "Nhanh hơn có ý nghĩa";
}

function csvValue(value) {
  if (value === null || value === undefined) return "";
  const text = String(value);
  return /[",\r\n]/.test(text) ? `"${text.replaceAll('"', '""')}"` : text;
}

function toCsv(rows) {
  const headers = Object.keys(rows[0]);
  return `${headers.join(",")}\n${rows.map((row) => headers.map((header) => csvValue(row[header])).join(",")).join("\n")}\n`;
}

export async function runStatisticalAnalysis() {
  const groups = await loadRuns();
  const combos = [...new Set([...groups.keys()].map((key) => key.split("|").slice(1).join("|")))]
    .map((key) => ({ workloadId: key.split("|")[0], concurrency: Number(key.split("|")[1]) }))
    .sort((a, b) => a.workloadId.localeCompare(b.workloadId, undefined, { numeric: true }) || a.concurrency - b.concurrency);

  const tests = [];
  for (const layer of LAYERS) {
    for (const combo of combos) {
      const a = groups.get(`${layer.baseline}|${combo.workloadId}|${combo.concurrency}`);
      const b = groups.get(`${layer.treatment}|${combo.workloadId}|${combo.concurrency}`);
      const la = a.map((run) => run.meanLatencyMs);
      const lb = b.map((run) => run.meanLatencyMs);
      const ta = a.map((run) => run.throughputOpsPerSecond);
      const tb = b.map((run) => run.throughputOpsPerSecond);
      const welch = welchTTest(la, lb);
      const mw = mannWhitneyU(la, lb);
      const baseMean = mean(la);
      const throughputWelch = welchTTest(ta, tb);
      tests.push({
        comparison: `${layer.treatment}/${layer.baseline}`,
        layer: layer.layer,
        workloadId: combo.workloadId,
        concurrency: combo.concurrency,
        n: `${la.length}+${lb.length}`,
        baselineMeanMs: round(baseMean),
        treatmentMeanMs: round(mean(lb)),
        baselineCi95Ms: round(tConfidenceHalfWidth(la)),
        treatmentCi95Ms: round(tConfidenceHalfWidth(lb)),
        latencyChangePercent: round(100 * welch.diff / baseMean, 3),
        latencyChangeCi95LowPercent: round(100 * welch.ciLow / baseMean, 3),
        latencyChangeCi95HighPercent: round(100 * welch.ciHigh / baseMean, 3),
        welchT: round(welch.t, 3),
        welchDf: round(welch.df, 2),
        welchP: welch.p,
        mannWhitneyP: mw.p,
        mannWhitneyMethod: mw.method,
        cliffsDelta: round(mw.cliffsDelta, 3),
        hedgesG: round(hedgesG(la, lb), 3),
        effectSize: effectSizeLabel(hedgesG(la, lb)),
        throughputChangePercent: round(100 * throughputWelch.diff / mean(ta), 3),
        throughputWelchP: throughputWelch.p,
        minimumDetectableEffectPercent: round(minimumDetectableEffectPercent(la, lb), 2),
        holmP: null,
        significantAt05: null,
        verdict: null
      });
    }
  }

  const adjusted = holmAdjust(tests.map((test) => test.welchP));
  tests.forEach((test, index) => {
    test.holmP = adjusted[index];
    test.significantAt05 = adjusted[index] < ALPHA;
    test.verdict = verdict(adjusted[index], test.latencyChangePercent);
    test.welchP = Number(test.welchP.toPrecision(4));
    test.mannWhitneyP = Number(test.mannWhitneyP.toPrecision(4));
    test.throughputWelchP = Number(test.throughputWelchP.toPrecision(4));
    test.holmP = Number(test.holmP.toPrecision(4));
  });

  const layerSummary = LAYERS.map((layer, index) => {
    const subset = tests.filter((test) => test.comparison === `${layer.treatment}/${layer.baseline}`);
    const changes = subset.map((test) => test.latencyChangePercent);
    const ci = bootstrapCi(changes, { seed: 20260822 + index });
    const throughput = bootstrapCi(subset.map((test) => test.throughputChangePercent), { seed: 20270822 + index });
    const sign = signTest(changes);
    const wilcoxon = wilcoxonSignedRank(changes);
    const g = median(subset.map((test) => test.hedgesG));
    return {
      comparison: `${layer.treatment}/${layer.baseline}`,
      layer: layer.layer,
      combinations: subset.length,
      medianLatencyChangePercent: round(ci.estimate, 3),
      medianLatencyChangeBootstrapCi95: `[${round(ci.low, 2)}; ${round(ci.high, 2)}]`,
      medianThroughputChangePercent: round(throughput.estimate, 3),
      medianThroughputChangeBootstrapCi95: `[${round(throughput.low, 2)}; ${round(throughput.high, 2)}]`,
      significantOverhead: subset.filter((test) => test.verdict === "Overhead có ý nghĩa").length,
      notSignificant: subset.filter((test) => test.verdict === "Không khác biệt có ý nghĩa").length,
      significantFaster: subset.filter((test) => test.verdict === "Nhanh hơn có ý nghĩa").length,
      positiveChanges: `${sign.positives}/${sign.n}`,
      signTestP: Number(sign.p.toPrecision(4)),
      wilcoxonSignedRankP: Number(wilcoxon.p.toPrecision(4)),
      medianHedgesG: round(g, 3),
      largeEffects: subset.filter((test) => test.effectSize === "large").length,
      medianMinimumDetectableEffectPercent: round(median(subset.map((test) => test.minimumDetectableEffectPercent)), 2),
      repetitionsNeededForMedianEffect: g > 0 ? requiredSampleSize(g) : null
    };
  });

  const output = {
    generatedAt: new Date().toISOString(),
    source: "benchmark/raw/C0-C4 (800 runs, original measurement 2026-08-22)",
    methodology: {
      unit: "repetition mean latency (n = 10 per configuration and workload/concurrency)",
      primaryTest: "Welch two-sample t-test, two-sided",
      robustnessCheck: "Mann-Whitney U (exact when no ties), Cliff's delta",
      effectSize: "Hedges' g; |g| <0.2 negligible, <0.5 small, <0.8 medium, otherwise large",
      multipleComparisons: `Holm-Bonferroni over the family of ${tests.length} incremental tests, alpha = ${ALPHA}`,
      layerAggregate: "median relative change across 16 combinations, percentile bootstrap 95% CI (10,000 resamples, seeded); exact sign test and Wilcoxon signed-rank on the 16 changes (combinations share one run sequence, so these are indicative, not independent replicates)",
      power: "minimumDetectableEffectPercent: smallest relative difference detectable with alpha=0.05 (unadjusted), power=0.80 and the observed variances; repetitionsNeededForMedianEffect: per-group n for the layer's median Hedges g",
      caveat: "Configurations were run in fixed order C0->C4; a significant difference is a difference between runs of two configurations and may still contain a time-drift component (see validation run C4->C3)."
    },
    layerSummary,
    tests
  };
  await writeFile(path.join(summaryRoot, "statistical-tests.json"), `${JSON.stringify(output, null, 2)}\n`, "utf8");
  await writeFile(path.join(summaryRoot, "statistical-tests.csv"), toCsv(tests), "utf8");
  await writeFile(path.join(summaryRoot, "statistical-layer-summary.csv"), toCsv(layerSummary), "utf8");
  console.table(layerSummary.map(({ comparison, medianLatencyChangePercent, medianLatencyChangeBootstrapCi95, significantOverhead, positiveChanges, signTestP, wilcoxonSignedRankP, medianHedgesG, medianMinimumDetectableEffectPercent, repetitionsNeededForMedianEffect }) => ({ comparison, median: medianLatencyChangePercent, ci: medianLatencyChangeBootstrapCi95, sig: significantOverhead, pos: positiveChanges, signP: signTestP, wilcoxP: wilcoxonSignedRankP, g: medianHedgesG, mde: medianMinimumDetectableEffectPercent, nNeeded: repetitionsNeededForMedianEffect })));
  return output;
}

if (path.resolve(process.argv[1] ?? "") === fileURLToPath(import.meta.url)) {
  runStatisticalAnalysis().catch((error) => {
    console.error(error);
    process.exitCode = 1;
  });
}
