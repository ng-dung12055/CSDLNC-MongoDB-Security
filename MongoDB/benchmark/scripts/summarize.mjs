import { readdir, readFile, writeFile } from "node:fs/promises";
import { fileURLToPath } from "node:url";
import path from "node:path";
import { CONFIGS, MAIN_CONFIGS, rootDir } from "../../scripts/lib/config.mjs";
import { mean, round, summarizeLatency } from "./lib/statistics.mjs";
import { workloadSpecifications } from "./lib/workloads.mjs";
import { median } from "./lib/inferential.mjs";

const rawRoot = path.join(rootDir, "benchmark", "raw");
const summaryRoot = path.join(rootDir, "benchmark", "summary");

async function rawFiles() {
  const files = [];
  for (const config of MAIN_CONFIGS) {
    const directory = path.join(rawRoot, config);
    let names = [];
    try { names = await readdir(directory); } catch { continue; }
    for (const name of names) if (name.endsWith(".json")) files.push(path.join(directory, name));
  }
  return files;
}

function csvValue(value) {
  if (value === null || value === undefined) return "";
  const text = typeof value === "object" ? JSON.stringify(value) : String(value);
  return /[",\r\n]/.test(text) ? `"${text.replaceAll('"', '""')}"` : text;
}

function toCsv(rows) {
  if (!rows.length) return "";
  const headers = Object.keys(rows[0]);
  return `${headers.join(",")}\n${rows.map((row) => headers.map((header) => csvValue(row[header])).join(",")).join("\n")}\n`;
}

function percentage(numerator, denominator) {
  return denominator === 0 || denominator === null || denominator === undefined ? null : (numerator / denominator) * 100;
}

export async function generateSummary() {
  const records = [];
  for (const filename of await rawFiles()) {
    const parsed = JSON.parse(await readFile(filename, "utf8"));
    if (parsed.schemaVersion === 1 && parsed.warmup === false) records.push(parsed);
  }
  if (!records.length) throw new Error("No raw benchmark JSON files were found.");

  const expectedRepetitions = Number(process.env.BENCHMARK_REPETITIONS ?? 10);
  const concurrencyLevels = String(process.env.BENCHMARK_CONCURRENCY_LEVELS ?? "1,5,10,20")
    .split(",").map(Number).filter((value) => Number.isInteger(value) && value > 0);
  const expectedSpecifications = workloadSpecifications(concurrencyLevels);

  const groups = new Map();
  for (const record of records) {
    if (record.totalOperations !== record.latenciesMs.length) {
      throw new Error(`Raw integrity error for ${record.config}/${record.workloadId}/c${record.concurrency}/run${record.repetition}: totalOperations does not match latency count.`);
    }
    const key = `${record.config}|${record.workloadId}|${record.concurrency}`;
    if (!groups.has(key)) groups.set(key, []);
    groups.get(key).push(record);
  }

  for (const config of MAIN_CONFIGS) {
    for (const specification of expectedSpecifications) {
      const key = `${config}|${specification.workloadId}|${specification.concurrency}`;
      const group = groups.get(key) ?? [];
      const repetitions = [...new Set(group.map((record) => record.repetition))].sort((a, b) => a - b);
      const expected = Array.from({ length: expectedRepetitions }, (_, index) => index + 1);
      if (group.length !== expectedRepetitions || JSON.stringify(repetitions) !== JSON.stringify(expected)) {
        throw new Error(`Incomplete raw benchmark group ${key}: expected repetitions ${expected.join(",")}, found ${repetitions.join(",") || "none"}.`);
      }
    }
  }

  const rows = [];
  for (const groupedRecords of groups.values()) {
    groupedRecords.sort((a, b) => a.repetition - b.repetition);
    const exemplar = groupedRecords[0];
    const latencies = groupedRecords.flatMap((record) => record.latenciesMs.filter(Number.isFinite));
    const runMeans = groupedRecords.map((record) => mean(record.latenciesMs.filter(Number.isFinite))).filter(Number.isFinite);
    const durationMs = groupedRecords.reduce((sum, record) => sum + record.totalDurationMs, 0);
    const totalOperations = groupedRecords.reduce((sum, record) => sum + record.totalOperations, 0);
    const errors = groupedRecords.reduce((sum, record) => sum + record.errors.length, 0);
    const resources = groupedRecords.flatMap((record) => record.resourceSamples ?? []);
    const cpu = resources.map((sample) => sample.cpuPercent).filter(Number.isFinite);
    const memoryMb = resources.map((sample) => sample.memoryBytes / 1024 ** 2).filter(Number.isFinite);
    const latency = summarizeLatency(latencies, runMeans);

    rows.push({
      config: exemplar.config,
      workloadId: exemplar.workloadId,
      workload: exemplar.workload,
      concurrency: exemplar.concurrency,
      repetitions: groupedRecords.length,
      datasetSize: exemplar.datasetSize,
      totalOperations,
      totalDurationMs: round(durationMs),
      throughputOpsPerSecond: round(totalOperations / (durationMs / 1000)),
      averageLatencyMs: round(latency.averageLatencyMs),
      medianRunMeanLatencyMs: round(median(runMeans)),
      p50LatencyMs: round(latency.p50LatencyMs),
      p95LatencyMs: round(latency.p95LatencyMs),
      p99LatencyMs: round(latency.p99LatencyMs),
      minLatencyMs: round(latency.minLatencyMs),
      maxLatencyMs: round(latency.maxLatencyMs),
      standardDeviationMs: round(latency.standardDeviationMs),
      confidenceInterval95Ms: round(latency.confidenceInterval95Ms),
      errorCount: errors,
      errorRatePercent: round(percentage(errors, totalOperations)),
      mongoCpuAveragePercent: round(mean(cpu)),
      mongoCpuPeakPercent: round(cpu.length ? Math.max(...cpu) : null),
      mongoMemoryAverageMb: round(mean(memoryMb)),
      mongoMemoryPeakMb: round(memoryMb.length ? Math.max(...memoryMb) : null),
      resourceSampleCount: resources.length,
      latencyOverheadVsC0Percent: null,
      throughputLossVsC0Percent: null,
      incrementalBaseline: null,
      incrementalLatencyOverheadPercent: null,
      incrementalThroughputLossPercent: null
    });
  }

  const configOrder = ["C0", "C1", "C2", "C3", "C4"];
  rows.sort((a, b) => a.workloadId.localeCompare(b.workloadId, undefined, { numeric: true }) || a.concurrency - b.concurrency || configOrder.indexOf(a.config) - configOrder.indexOf(b.config));
  const byIdentity = new Map(rows.map((row) => [`${row.config}|${row.workloadId}|${row.concurrency}`, row]));
  for (const row of rows) {
    const c0 = byIdentity.get(`C0|${row.workloadId}|${row.concurrency}`);
    if (c0) {
      row.latencyOverheadVsC0Percent = round(percentage(row.averageLatencyMs - c0.averageLatencyMs, c0.averageLatencyMs));
      row.throughputLossVsC0Percent = round(percentage(c0.throughputOpsPerSecond - row.throughputOpsPerSecond, c0.throughputOpsPerSecond));
    }
    const position = configOrder.indexOf(row.config);
    if (position > 0) {
      const previousConfig = configOrder[position - 1];
      const previous = byIdentity.get(`${previousConfig}|${row.workloadId}|${row.concurrency}`);
      if (previous) {
        row.incrementalBaseline = previousConfig;
        row.incrementalLatencyOverheadPercent = round(percentage(row.averageLatencyMs - previous.averageLatencyMs, previous.averageLatencyMs));
        row.incrementalThroughputLossPercent = round(percentage(previous.throughputOpsPerSecond - row.throughputOpsPerSecond, previous.throughputOpsPerSecond));
      }
    }
  }

  const controlLabels = {
    C0: [],
    C1: ["Authentication/access control"],
    C2: ["Authentication", "Least-privilege RBAC"],
    C3: ["Authentication", "Least-privilege RBAC", "TLS"],
    C4: ["Authentication", "Least-privilege RBAC", "TLS", "Explicit CSFLE"]
  };
  const matrix = configOrder.map((config) => {
    const reference = byIdentity.get(`${config}|W3|1`);
    const features = CONFIGS[config];
    return {
      config,
      authentication: features.auth ? "Yes" : "No",
      rbac: features.rbac === "least-privilege" ? "Least Privilege" : features.rbac ? "Basic" : "No",
      tls: features.tls ? "Yes" : "No",
      fieldEncryption: features.encryption ? "Explicit CSFLE" : "No",
      securityChecklist: `${controlLabels[config].length}/4`,
      implementedControls: controlLabels[config].join("; ") || "None (isolated baseline only)",
      metricBasis: "W3 READ_BY_INDEX, concurrency=1",
      averageLatencyMs: reference?.averageLatencyMs ?? null,
      p95LatencyMs: reference?.p95LatencyMs ?? null,
      throughputOpsPerSecond: reference?.throughputOpsPerSecond ?? null,
      mongoCpuAveragePercent: reference?.mongoCpuAveragePercent ?? null,
      mongoMemoryAverageMb: reference?.mongoMemoryAverageMb ?? null
    };
  });

  const resourceSampleCount = records.reduce((sum, record) => sum + (record.resourceSamples?.length ?? 0), 0);
  const resourceSamplingWarningRunCount = records.filter((record) => (record.resourceSamplingErrors?.length ?? 0) > 0).length;
  const methodology = {
    configurationOrder: [...MAIN_CONFIGS],
    rawRunCount: records.length,
    expectedRepetitions,
    percentileSource: "per-operation raw latency",
    confidenceInterval: "95% CI of repetition mean latency, Student t with n-1 df (was 1.96 before the upgrade)",
    resourceSampleCount,
    resourceSamplingWarningRunCount,
    resourceSamplingWarningMeaning: "For a workload shorter than one docker-stats sampling cycle, the nearest completed sample was retained and the raw run was marked.",
    securityMatrixMetricBasis: "W3 READ_BY_INDEX at concurrency 1"
  };
  await writeFile(path.join(summaryRoot, "benchmark-summary.json"), `${JSON.stringify({ generatedAt: new Date().toISOString(), methodology, rows }, null, 2)}\n`, "utf8");
  await writeFile(path.join(summaryRoot, "benchmark-summary.csv"), toCsv(rows), "utf8");
  await writeFile(path.join(summaryRoot, "security-performance-matrix.json"), `${JSON.stringify({ rubric: "Checklist count of four implemented controls: authentication, least-privilege RBAC, TLS, explicit CSFLE. It is not a subjective security score.", rows: matrix }, null, 2)}\n`, "utf8");
  await writeFile(path.join(summaryRoot, "security-performance-matrix.csv"), toCsv(matrix), "utf8");
  console.log(`Summarized ${records.length} raw runs into ${rows.length} comparable rows.`);
  return { rows, matrix };
}

if (path.resolve(process.argv[1] ?? "") === fileURLToPath(import.meta.url)) {
  generateSummary().catch((error) => {
    console.error(error);
    process.exitCode = 1;
  });
}
