// E21: rerun of the security suites after the error-classification fix of 19/12/2026.
//
// Before the fix, run-security-tests.mjs scored any thrown error as PASS in a denial test and
// run-attack-matrix.mjs recorded any failure as BLOCKED. Both now accept a denial only for the expected
// refusal (scripts/security/lib/outcome-classifier.mjs); a connection error, a timeout or an unexpected
// error is ERROR. Both suites also run a preflight (every identity authenticates) before any verdict.
//
// Steps, each on fresh containers seeded with the usual 10,000 synthetic employees:
//   1. SEC01-SEC15 on C4.   2. SEC01-SEC22 on C5.   3. Attack matrix A1-A9 on C0-C5.
// Writes only under benchmark/extension/e21/. Does not touch any earlier result file.
//
// Run from MongoDB/:  node benchmark/scripts/extra/run-e21.mjs
import { execFileSync } from "node:child_process";
import { createHash } from "node:crypto";
import { mkdir, readFile, writeFile } from "node:fs/promises";
import path from "node:path";
import { ALL_CONFIGS, rootDir } from "../../../scripts/lib/config.mjs";
import { startConfig, stopConfig } from "../../../scripts/lab.mjs";
import { seedDatabase } from "../../../scripts/seed/seed.mjs";
import { runSecurityTests } from "../../../scripts/security/run-security-tests.mjs";
import { runAttackMatrix } from "../../../scripts/security/run-attack-matrix.mjs";
import { hostInfo } from "../../../scripts/security/lib/probe-common.mjs";

const OUT = path.join(rootDir, "benchmark", "extension", "e21");
const SCRIPTS = [
  "scripts/security/lib/outcome-classifier.mjs",
  "scripts/security/run-security-tests.mjs",
  "scripts/security/run-attack-matrix.mjs",
  "benchmark/scripts/extra/run-e21.mjs"
];

async function sha256(relative) {
  return createHash("sha256").update(await readFile(path.join(rootDir, relative))).digest("hex");
}

function quiet(executable, args) {
  try {
    return execFileSync(executable, args, { cwd: rootDir, encoding: "utf8", windowsHide: true }).trim();
  } catch {
    return null;
  }
}

await mkdir(OUT, { recursive: true });
const startedAt = new Date().toISOString();
const meta = {
  experiment: "E21",
  startedAt,
  host: hostInfo(),
  docker: quiet("docker", ["version", "--format", "{{.Server.Version}}"]),
  gitHead: quiet("git", ["rev-parse", "--short", "HEAD"]),
  scriptsSha256: Object.fromEntries(await Promise.all(SCRIPTS.map(async (file) => [file, await sha256(file)]))),
  note: "Scripts were modified after commit gitHead (error classification); their SHA-256 identifies the version used."
};
const summary = { sec: {}, attackMatrix: null };

for (const config of ["C4", "C5"]) {
  console.log(`\n=== E21 SEC on ${config}: fresh start + seed`);
  startConfig(config, { fresh: true });
  try {
    const dataset = await seedDatabase(config, { outputDir: path.join(OUT, "datasets") });
    const results = await runSecurityTests(config, { outputDir: path.join(OUT, "security") });
    summary.sec[config] = {
      dataset: dataset.logicalDatasetSha256,
      total: results.length,
      PASS: results.filter((r) => r.status === "PASS").length,
      FAIL: results.filter((r) => r.status === "FAIL").length,
      ERROR: results.filter((r) => r.status === "ERROR").length
    };
  } finally {
    stopConfig(config, { volumes: true });
  }
}

console.log("\n=== E21 attack matrix on C0-C5");
const matrix = await runAttackMatrix(ALL_CONFIGS, { outputDir: path.join(OUT, "attack-matrix") });
summary.attackMatrix = Object.fromEntries(Object.entries(matrix.matrix).map(([config, attacks]) => {
  const outcomes = Object.values(attacks).map((a) => a.outcome);
  return [config, { BLOCKED: outcomes.filter((o) => o === "BLOCKED").length, SUCCEEDED: outcomes.filter((o) => o === "SUCCEEDED").length, ERROR: outcomes.filter((o) => o === "ERROR").length }];
}));
summary.datasetChecksums = matrix.datasetChecksums;

await writeFile(path.join(OUT, "e21-run.json"), `${JSON.stringify({ ...meta, finishedAt: new Date().toISOString(), summary }, null, 2)}\n`, "utf8");
console.log(JSON.stringify(summary, null, 2));
