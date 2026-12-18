import { studentTQuantile } from "./inferential.mjs";

export function percentile(sortedValues, percentileValue) {
  if (sortedValues.length === 0) return null;
  const position = (sortedValues.length - 1) * percentileValue;
  const lower = Math.floor(position);
  const upper = Math.ceil(position);
  if (lower === upper) return sortedValues[lower];
  const weight = position - lower;
  return sortedValues[lower] * (1 - weight) + sortedValues[upper] * weight;
}

export function mean(values) {
  return values.length ? values.reduce((sum, value) => sum + value, 0) / values.length : null;
}

export function standardDeviation(values) {
  if (values.length < 2) return 0;
  const average = mean(values);
  const variance = values.reduce((sum, value) => sum + (value - average) ** 2, 0) / (values.length - 1);
  return Math.sqrt(variance);
}

export function summarizeLatency(values, runMeans = []) {
  if (!values.length) {
    return { averageLatencyMs: null, p50LatencyMs: null, p95LatencyMs: null, p99LatencyMs: null, minLatencyMs: null, maxLatencyMs: null, standardDeviationMs: null, confidenceInterval95Ms: null };
  }
  const sorted = [...values].sort((a, b) => a - b);
  const means = runMeans.length ? runMeans : values;
  // Small-sample interval: with n = 10 repetitions the normal quantile 1.96 understates
  // the half-width by ~13%; use Student's t with n-1 degrees of freedom (t(0.975, 9) = 2.262).
  const ci = means.length > 1 ? studentTQuantile(0.975, means.length - 1) * standardDeviation(means) / Math.sqrt(means.length) : null;
  return {
    averageLatencyMs: mean(values),
    p50LatencyMs: percentile(sorted, 0.5),
    p95LatencyMs: percentile(sorted, 0.95),
    p99LatencyMs: percentile(sorted, 0.99),
    minLatencyMs: sorted[0],
    maxLatencyMs: sorted.at(-1),
    standardDeviationMs: standardDeviation(values),
    confidenceInterval95Ms: ci
  };
}

export function round(value, digits = 4) {
  return value === null || value === undefined || !Number.isFinite(value) ? null : Number(value.toFixed(digits));
}

