import { execFileSync } from "node:child_process";
import { access, mkdir, readFile, readdir, stat, writeFile } from "node:fs/promises";
import path from "node:path";
import { MAIN_CONFIGS, composeFile, rootDir } from "./lib/config.mjs";
import { startConfig } from "./lab.mjs";
import { seedDatabase } from "./seed/seed.mjs";
import { runSecurityTests } from "./security/run-security-tests.mjs";
import { captureEnvironment } from "../benchmark/scripts/capture-environment.mjs";
import { generateChapter5 } from "../benchmark/scripts/generate-chapter5.mjs";
import { generateCharts } from "../benchmark/scripts/generate-charts.mjs";
import { runBenchmark } from "../benchmark/scripts/run-benchmark.mjs";
import { generateSummary } from "../benchmark/scripts/summarize.mjs";

const configs = [...MAIN_CONFIGS];
const verificationRoot = path.join(rootDir, "benchmark", "evidence", "verification");

async function assertFile(relativePath, minimumBytes = 1) {
  const absolutePath = path.join(rootDir, relativePath);
  await access(absolutePath);
  const details = await stat(absolutePath);
  if (!details.isFile() || details.size < minimumBytes) throw new Error(`Required artifact is empty: ${relativePath}`);
  return details.size;
}

async function countJson(directory) {
  return (await readdir(directory)).filter((name) => name.endsWith(".json")).length;
}

function validateCompose(config) {
  execFileSync("docker", ["compose", "-f", composeFile(config), "-p", `mongodb-security-${config.toLowerCase()}`, "config", "--quiet"], {
    cwd: rootDir,
    windowsHide: true,
    stdio: "pipe"
  });
}

export async function verifyRepository() {
  const startedAt = new Date().toISOString();
  await mkdir(verificationRoot, { recursive: true });
  const smoke = [];

  for (const config of configs) {
    validateCompose(config);
    startConfig(config, { fresh: true });
    const dataset = await seedDatabase(config);
    await captureEnvironment(config);
    const outputDir = path.join(verificationRoot, "raw", config);
    await runBenchmark(config, {
      repetitions: 1,
      operations: 20,
      warmupOperations: 5,
      aggregationOperations: 2,
      concurrencyLevels: "1,5",
      sampleIntervalMs: 100,
      outputDir
    });
    const rawFileCount = await countJson(outputDir);
    if (rawFileCount !== 12) throw new Error(`Expected 12 smoke raw files for ${config}, found ${rawFileCount}.`);
    smoke.push({ config, dataset, rawFileCount });
  }

  const securityResults = await runSecurityTests("C4");
  const summary = await generateSummary();
  await generateCharts();
  await generateChapter5();

  const rawCounts = {};
  for (const config of configs) {
    rawCounts[config] = await countJson(path.join(rootDir, "benchmark", "raw", config));
    if (rawCounts[config] !== 160) throw new Error(`Expected 160 main raw files for ${config}, found ${rawCounts[config]}.`);
  }
  if (summary.rows.length !== 80) throw new Error(`Expected 80 summary rows, found ${summary.rows.length}.`);
  if (summary.rows.some((row) => row.repetitions !== 10 || row.errorCount !== 0)) {
    throw new Error("Main summary must contain 10 repetitions and zero operation errors for every row.");
  }
  if (securityResults.length !== 15 || securityResults.some((result) => result.status !== "PASS")) {
    throw new Error("SEC01-SEC15 did not all pass during verification.");
  }

  const checksums = new Set(smoke.map((item) => item.dataset.logicalDatasetSha256));
  if (checksums.size !== 1) throw new Error("Fresh verification seed checksums differ between C0-C4.");
  const employeeIndexes = smoke.map((item) => item.dataset.indexes.map((index) => `${index.name}:${JSON.stringify(index.key)}`).sort().join("|"));
  if (new Set(employeeIndexes).size !== 1) throw new Error("Fresh verification employee indexes differ between C0-C4.");

  const charts = [
    "throughput-c0-c4", "average-latency-c0-c4", "p95-latency-c0-c4", "p99-latency-c0-c4",
    "mongodb-cpu-c0-c4", "mongodb-memory-c0-c4", "throughput-by-concurrency",
    "latency-by-concurrency", "field-encryption-overhead"
  ];
  for (const chart of charts) {
    await assertFile(`benchmark/charts/${chart}.png`, 1000);
    await assertFile(`benchmark/charts/${chart}.svg`, 500);
  }
  for (const required of [
    "benchmark/summary/benchmark-summary.csv",
    "benchmark/summary/benchmark-summary.json",
    "benchmark/summary/security-test-results.csv",
    "benchmark/summary/security-test-results.json",
    "benchmark/summary/security-performance-matrix.csv",
    "docs/CHAPTER_5_RESULTS.md",
    "docs/EXPERIMENT_SETUP.md",
    "docs/TLS_SETUP.md",
    "docs/mongodb-edition-security-matrix.md",
    "benchmark/README.md"
  ]) await assertFile(required, 100);

  const chapter = await readFile(path.join(rootDir, "docs", "CHAPTER_5_RESULTS.md"), "utf8");
  for (let section = 1; section <= 17; section += 1) {
    if (!chapter.includes(`## 5.${section}.`)) throw new Error(`Chapter 5 is missing section 5.${section}.`);
  }

  const auditArguments = ["audit", "--omit=dev", "--audit-level=high"];
  if (process.platform === "win32") {
    const npmCli = process.env.npm_execpath
      ?? path.join(path.dirname(process.execPath), "node_modules", "npm", "bin", "npm-cli.js");
    execFileSync(process.execPath, [npmCli, ...auditArguments], { cwd: rootDir, windowsHide: true, stdio: "pipe" });
  } else {
    execFileSync("npm", auditArguments, { cwd: rootDir, windowsHide: true, stdio: "pipe" });
  }
  const report = {
    startedAt,
    completedAt: new Date().toISOString(),
    status: "PASS",
    freshConfigurationSmoke: smoke.map((item) => ({
      config: item.config,
      employeeCount: item.dataset.employeeCount,
      logicalDatasetSha256: item.dataset.logicalDatasetSha256,
      rawFileCount: item.rawFileCount
    })),
    mainBenchmark: { rawCounts, summaryRows: summary.rows.length, operationErrors: summary.rows.reduce((sum, row) => sum + row.errorCount, 0) },
    securityTests: { passed: securityResults.filter((result) => result.status === "PASS").length, total: securityResults.length },
    charts: { png: charts.length, svg: charts.length },
    dependencyAudit: "npm audit --omit=dev --audit-level=high passed"
  };
  await writeFile(path.join(verificationRoot, "verification-report.json"), `${JSON.stringify(report, null, 2)}\n`, "utf8");
  console.log(JSON.stringify(report, null, 2));
  return report;
}

verifyRepository().catch((error) => {
  console.error(error);
  process.exitCode = 1;
});
