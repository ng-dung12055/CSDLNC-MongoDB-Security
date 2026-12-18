// Re-analysis of the RCBD replication (no new measurement): layer-level 95% CI by block bootstrap.
// The original layer CI (rcbd-layer-summary.csv) resamples the 8 per-workload estimates, which are
// not independent because all 8 workloads ran in the same 20 blocks. Here the unit of resampling is
// the block: each resample draws 20 blocks with replacement, the SAME draw is used for all 8
// workloads, each workload's estimate is recomputed as the median over the drawn blocks of
// r_b = p50(treatment, b) / p50(baseline, b) - 1, and the layer estimate is the median of the 8.
// Point estimates therefore equal those of rcbd-layer-summary.csv; only the CI changes.
// Output: benchmark/extension/reanalysis/rcbd-block-bootstrap.json
import { readFileSync, readdirSync } from "node:fs";
import { mkdir, writeFile } from "node:fs/promises";
import path from "node:path";
import { fileURLToPath } from "node:url";
import { percentile } from "../lib/statistics.mjs";
import { median } from "../lib/inferential.mjs";

const benchmarkDir = path.resolve(path.dirname(fileURLToPath(import.meta.url)), "..", "..");
const rcbdDir = path.join(benchmarkDir, "extension", "rcbd");
const RESAMPLES = 10_000;
const SEED = 20261218;
const PAIRS = [["C0", "C1"], ["C1", "C2"], ["C2", "C3"], ["C3", "C4"], ["C4", "C5"], ["C0", "C4"]];

function seededRandom(seed) { // same generator as lib/inferential.mjs
  let state = seed >>> 0;
  return () => {
    state += 0x6d2b79f5;
    let value = state;
    value = Math.imul(value ^ (value >>> 15), value | 1);
    value ^= value + Math.imul(value ^ (value >>> 7), value | 61);
    return ((value ^ (value >>> 14)) >>> 0) / 4294967296;
  };
}

const design = JSON.parse(readFileSync(path.join(rcbdDir, "design.json"), "utf8"));
const keys = design.workloads.map((w) => `${w.workloadId}c${w.concurrency}`);
const p50 = {}; // p50[config][workload][block]
for (const name of readdirSync(path.join(rcbdDir, "raw")).filter((f) => f.endsWith(".json"))) {
  const record = JSON.parse(readFileSync(path.join(rcbdDir, "raw", name), "utf8"));
  for (const w of record.workloads) {
    const sorted = [...w.latenciesMs].sort((a, b) => a - b);
    ((p50[record.config] ??= {})[`${w.workloadId}c${w.concurrency}`] ??= {})[record.block] = percentile(sorted, 0.5);
  }
}
const blocks = Object.keys(p50.C0[keys[0]]).map(Number).sort((a, b) => a - b);

const rows = PAIRS.map(([base, treat], index) => {
  // r[k][i]: relative change (%) of workload k in block i
  const r = keys.map((k) => blocks.map((b) => 100 * (p50[treat][k][b] / p50[base][k][b] - 1)));
  const layer = (draw) => median(r.map((rk) => median(draw.map((i) => rk[i]))));
  const all = blocks.map((_, i) => i);
  const random = seededRandom(SEED + index);
  const estimates = [];
  for (let s = 0; s < RESAMPLES; s += 1) estimates.push(layer(all.map(() => Math.floor(random() * blocks.length))));
  estimates.sort((a, b) => a - b);
  return {
    comparison: `${treat}/${base}`,
    workloads: keys.length,
    blocks: blocks.length,
    medianLatencyChangePercent: layer(all),
    blockBootstrapCi95: [estimates[Math.floor(0.025 * RESAMPLES)], estimates[Math.ceil(0.975 * RESAMPLES) - 1]],
    resamplesAtOrBelowZero: estimates.filter((e) => e <= 0).length
  };
});

for (const row of rows) console.log(`${row.comparison}: ${row.medianLatencyChangePercent.toFixed(3)}% [${row.blockBootstrapCi95.map((x) => x.toFixed(2)).join("; ")}]`);
const outputDir = path.join(benchmarkDir, "extension", "reanalysis");
await mkdir(outputDir, { recursive: true });
await writeFile(path.join(outputDir, "rcbd-block-bootstrap.json"), `${JSON.stringify({
  generatedAt: new Date().toISOString(),
  source: "benchmark/extension/rcbd/raw (RCBD of 26/11/2026, 20 blocks x 6 configurations x 8 workloads)",
  method: "block bootstrap: 20 blocks drawn with replacement, same draw for all 8 workloads; per-workload median of r_b over drawn blocks; layer = median of 8",
  resamples: RESAMPLES, seed: SEED, workloads: keys, rows
}, null, 2)}\n`, "utf8");
