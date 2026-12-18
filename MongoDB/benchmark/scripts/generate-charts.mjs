import { mkdir, readFile, writeFile } from "node:fs/promises";
import { fileURLToPath } from "node:url";
import path from "node:path";
import sharp from "sharp";
import { rootDir } from "../../scripts/lib/config.mjs";

const colors = { C0: "#6b7280", C1: "#2563eb", C2: "#0891b2", C3: "#7c3aed", C4: "#dc2626" };
const width = 1280;
const height = 720;
const margin = { left: 105, right: 40, top: 85, bottom: 100 };

function xml(value) {
  return String(value).replaceAll("&", "&amp;").replaceAll("<", "&lt;").replaceAll(">", "&gt;").replaceAll('"', "&quot;");
}

function numberLabel(value) {
  if (value === null || value === undefined) return "N/A";
  if (Math.abs(value) >= 1000) return value.toFixed(0);
  if (Math.abs(value) >= 10) return value.toFixed(1);
  return value.toFixed(3);
}

function frame(title, yLabel, body, legend = "") {
  return `<svg xmlns="http://www.w3.org/2000/svg" width="${width}" height="${height}" viewBox="0 0 ${width} ${height}">
  <rect width="100%" height="100%" fill="#ffffff"/>
  <text x="${width / 2}" y="38" text-anchor="middle" font-family="Arial, sans-serif" font-size="25" font-weight="700" fill="#111827">${xml(title)}</text>
  <text transform="translate(28 ${height / 2}) rotate(-90)" text-anchor="middle" font-family="Arial, sans-serif" font-size="15" fill="#374151">${xml(yLabel)}</text>
  ${body}
  ${legend}
  <text x="${width - 20}" y="${height - 16}" text-anchor="end" font-family="Arial, sans-serif" font-size="11" fill="#6b7280">Nguồn: benchmark-summary.json</text>
</svg>`;
}

function axes(maxValue, categories) {
  const chartWidth = width - margin.left - margin.right;
  const chartHeight = height - margin.top - margin.bottom;
  const lines = [];
  for (let step = 0; step <= 5; step += 1) {
    const y = margin.top + chartHeight - chartHeight * (step / 5);
    const value = maxValue * step / 5;
    lines.push(`<line x1="${margin.left}" y1="${y}" x2="${width - margin.right}" y2="${y}" stroke="#e5e7eb" stroke-width="1"/>`);
    lines.push(`<text x="${margin.left - 12}" y="${y + 4}" text-anchor="end" font-family="Arial, sans-serif" font-size="12" fill="#4b5563">${xml(numberLabel(value))}</text>`);
  }
  const groupWidth = chartWidth / categories.length;
  categories.forEach((category, index) => {
    const x = margin.left + groupWidth * (index + 0.5);
    lines.push(`<text x="${x}" y="${margin.top + chartHeight + 28}" text-anchor="middle" font-family="Arial, sans-serif" font-size="13" fill="#111827">${xml(category)}</text>`);
  });
  lines.push(`<line x1="${margin.left}" y1="${margin.top}" x2="${margin.left}" y2="${margin.top + chartHeight}" stroke="#374151"/>`);
  lines.push(`<line x1="${margin.left}" y1="${margin.top + chartHeight}" x2="${width - margin.right}" y2="${margin.top + chartHeight}" stroke="#374151"/>`);
  return { markup: lines.join("\n"), chartWidth, chartHeight, groupWidth };
}

function legend(seriesNames) {
  const startX = width / 2 - (seriesNames.length * 100) / 2;
  return seriesNames.map((name, index) => `<rect x="${startX + index * 105}" y="55" width="14" height="14" rx="2" fill="${colors[name] ?? "#111827"}"/><text x="${startX + index * 105 + 20}" y="67" font-family="Arial, sans-serif" font-size="12" fill="#374151">${xml(name)}</text>`).join("\n");
}

function barChart(title, yLabel, categories, series) {
  const allValues = series.flatMap((item) => item.values).filter(Number.isFinite);
  const rawMax = allValues.length ? Math.max(...allValues) : 1;
  const maxValue = rawMax === 0 ? 1 : rawMax * 1.12;
  const axis = axes(maxValue, categories);
  const barArea = axis.groupWidth * 0.78;
  const barWidth = barArea / Math.max(series.length, 1);
  const bars = [];
  series.forEach((item, seriesIndex) => {
    item.values.forEach((value, categoryIndex) => {
      if (!Number.isFinite(value)) return;
      const barHeight = axis.chartHeight * value / maxValue;
      const x = margin.left + axis.groupWidth * categoryIndex + (axis.groupWidth - barArea) / 2 + seriesIndex * barWidth;
      const y = margin.top + axis.chartHeight - barHeight;
      bars.push(`<rect x="${x + 1}" y="${y}" width="${Math.max(1, barWidth - 2)}" height="${barHeight}" rx="2" fill="${colors[item.name] ?? "#111827"}"/>`);
    });
  });
  return frame(title, yLabel, `${axis.markup}\n${bars.join("\n")}`, legend(series.map((item) => item.name)));
}

function lineChart(title, yLabel, categories, series) {
  const allValues = series.flatMap((item) => item.values).filter(Number.isFinite);
  const rawMax = allValues.length ? Math.max(...allValues) : 1;
  const maxValue = rawMax === 0 ? 1 : rawMax * 1.12;
  const axis = axes(maxValue, categories);
  const markup = [];
  series.forEach((item) => {
    const points = item.values.map((value, index) => {
      if (!Number.isFinite(value)) return null;
      const x = margin.left + axis.groupWidth * (index + 0.5);
      const y = margin.top + axis.chartHeight - axis.chartHeight * value / maxValue;
      return { x, y, value };
    });
    const connected = points.filter(Boolean).map((point) => `${point.x},${point.y}`).join(" ");
    if (connected) markup.push(`<polyline points="${connected}" fill="none" stroke="${colors[item.name] ?? "#111827"}" stroke-width="3"/>`);
    for (const point of points.filter(Boolean)) markup.push(`<circle cx="${point.x}" cy="${point.y}" r="4" fill="${colors[item.name] ?? "#111827"}"/>`);
  });
  return frame(title, yLabel, `${axis.markup}\n${markup.join("\n")}`, legend(series.map((item) => item.name)));
}

async function saveChart(filename, svg) {
  const outputDir = path.join(rootDir, "benchmark", "charts");
  await mkdir(outputDir, { recursive: true });
  await writeFile(path.join(outputDir, `${filename}.svg`), svg, "utf8");
  await sharp(Buffer.from(svg)).png().toFile(path.join(outputDir, `${filename}.png`));
}

export async function generateCharts() {
  const summary = JSON.parse(await readFile(path.join(rootDir, "benchmark", "summary", "benchmark-summary.json"), "utf8"));
  const rows = summary.rows;
  const configs = ["C0", "C1", "C2", "C3", "C4"];
  const coreWorkloads = ["W1", "W2", "W3", "W4", "W5", "W6", "W7", "W10"];
  const valueFor = (config, workloadId, concurrency, field) => rows.find((row) => row.config === config && row.workloadId === workloadId && row.concurrency === concurrency)?.[field] ?? null;
  const seriesFor = (workloads, field, selectedConfigs = configs) => selectedConfigs.map((config) => ({ name: config, values: workloads.map((workloadId) => valueFor(config, workloadId, 1, field)) }));

  await saveChart("throughput-c0-c4", barChart("Throughput theo cấu hình bảo mật", "Operations/second", coreWorkloads, seriesFor(coreWorkloads, "throughputOpsPerSecond")));
  await saveChart("average-latency-c0-c4", barChart("Average latency theo cấu hình bảo mật", "Milliseconds", coreWorkloads, seriesFor(coreWorkloads, "averageLatencyMs")));
  await saveChart("p95-latency-c0-c4", barChart("P95 latency theo cấu hình bảo mật", "Milliseconds", coreWorkloads, seriesFor(coreWorkloads, "p95LatencyMs")));
  await saveChart("p99-latency-c0-c4", barChart("P99 latency theo cấu hình bảo mật", "Milliseconds", coreWorkloads, seriesFor(coreWorkloads, "p99LatencyMs")));
  await saveChart("mongodb-cpu-c0-c4", barChart("MongoDB container CPU trung bình", "CPU (%)", coreWorkloads, seriesFor(coreWorkloads, "mongoCpuAveragePercent")));
  await saveChart("mongodb-memory-c0-c4", barChart("MongoDB container memory trung bình", "Memory (MiB)", coreWorkloads, seriesFor(coreWorkloads, "mongoMemoryAverageMb")));

  const concurrency = [...new Set(rows.filter((row) => row.workloadId === "W8").map((row) => row.concurrency))].sort((a, b) => a - b);
  const concurrentSeries = (field) => configs.map((config) => ({ name: config, values: concurrency.map((level) => valueFor(config, "W8", level, field)) }));
  await saveChart("throughput-by-concurrency", lineChart("Concurrent read throughput", "Operations/second", concurrency.map(String), concurrentSeries("throughputOpsPerSecond")));
  await saveChart("latency-by-concurrency", lineChart("Concurrent read average latency", "Milliseconds", concurrency.map(String), concurrentSeries("averageLatencyMs")));
  await saveChart("field-encryption-overhead", barChart("Overhead của mã hóa trường: C3 so với C4", "Average latency (ms)", ["W5", "W10"], seriesFor(["W5", "W10"], "averageLatencyMs", ["C3", "C4"])));

  console.log("Generated 9 charts in PNG and SVG formats from benchmark-summary.json.");
}

if (path.resolve(process.argv[1] ?? "") === fileURLToPath(import.meta.url)) {
  generateCharts().catch((error) => {
    console.error(error);
    process.exitCode = 1;
  });
}

