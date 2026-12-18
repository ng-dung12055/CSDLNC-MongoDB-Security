/**
 * Runs every post-study extension experiment end to end (≈ 45 min on an i7-14700K).
 * The original C0-C4 raw data in benchmark/raw is never touched; all new artefacts go
 * to benchmark/extension/ (plus the re-analysis files in benchmark/summary/).
 *
 *   E1  attack matrix C0-C5                 scripts/security/run-attack-matrix.mjs
 *   E1b SEC01-SEC22 on hardened C5          scripts/security/run-security-tests.mjs C5
 *   E2  encrypted-field query & leakage     benchmark/scripts/run-encrypted-query.mjs
 *   E3  key management (rotation, shred)    scripts/security/run-key-management.mjs
 *   E4  RCBD replication C0-C5 (20 blocks)  benchmark/scripts/run-randomized-blocks.mjs
 *   S   inferential re-analysis of the original 800 runs + RCBD analysis + charts
 *
 * Usage: npm run extension:all [-- --skip-rcbd]
 */
import { runAttackMatrix } from "./security/run-attack-matrix.mjs";
import { runSecurityTests } from "./security/run-security-tests.mjs";
import { runKeyManagementExperiment } from "./security/run-key-management.mjs";
import { startConfig, stopAll } from "./lab.mjs";
import { seedDatabase } from "./seed/seed.mjs";
import { rootDir } from "./lib/config.mjs";
import path from "node:path";
import { runEncryptedQueryExperiment } from "../benchmark/scripts/run-encrypted-query.mjs";
import { runRandomizedBlocks } from "../benchmark/scripts/run-randomized-blocks.mjs";
import { analyzeRandomizedBlocks } from "../benchmark/scripts/analyze-randomized-blocks.mjs";
import { runStatisticalAnalysis } from "../benchmark/scripts/statistical-analysis.mjs";
import { generateExtensionCharts } from "../benchmark/scripts/generate-extension-charts.mjs";
import { runReplicaQe } from "../benchmark/scripts/run-replica-qe.mjs";

async function main() {
  await runAttackMatrix();
  startConfig("C5", { fresh: true });
  await seedDatabase("C5", { outputDir: path.join(rootDir, "benchmark", "extension", "security", "datasets") });
  const c5 = await runSecurityTests("C5");
  if (c5.some((result) => result.status !== "PASS")) throw new Error("C5 security suite has failures.");
  await runEncryptedQueryExperiment();
  await runKeyManagementExperiment();
  await runReplicaQe();
  if (!process.argv.includes("--skip-rcbd")) await runRandomizedBlocks({ blocks: 20 });
  await runStatisticalAnalysis();
  await analyzeRandomizedBlocks();
  await generateExtensionCharts();
  stopAll({ volumes: true });
}

main().catch((error) => {
  console.error(error);
  process.exitCode = 1;
});
