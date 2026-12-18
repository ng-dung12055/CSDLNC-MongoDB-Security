/**
 * Small, dependency-free inferential statistics toolkit used by
 * statistical-analysis.mjs. All functions are deterministic.
 *
 * References: Welch (1947); Mann & Whitney (1947); Hedges & Olkin (1985);
 * Holm (1979); Efron & Tibshirani (1993); Georges et al. (OOPSLA 2007).
 */
import { mean, standardDeviation } from "./statistics.mjs";

// ---------- special functions ----------
const LANCZOS = [676.5203681218851, -1259.1392167224028, 771.32342877765313, -176.61502916214059, 12.507343278686905, -0.13857109526572012, 9.9843695780195716e-6, 1.5056327351493116e-7];

export function logGamma(x) {
  if (x < 0.5) return Math.log(Math.PI / Math.sin(Math.PI * x)) - logGamma(1 - x);
  x -= 1;
  let a = 0.99999999999980993;
  const t = x + 7.5;
  for (let i = 0; i < LANCZOS.length; i += 1) a += LANCZOS[i] / (x + i + 1);
  return 0.5 * Math.log(2 * Math.PI) + (x + 0.5) * Math.log(t) - t + Math.log(a);
}

function betaContinuedFraction(a, b, x) {
  const MAX_ITER = 300;
  const EPS = 3e-14;
  const FPMIN = 1e-300;
  let c = 1;
  let d = 1 - (a + b) * x / (a + 1);
  if (Math.abs(d) < FPMIN) d = FPMIN;
  d = 1 / d;
  let h = d;
  for (let m = 1; m <= MAX_ITER; m += 1) {
    const m2 = 2 * m;
    let aa = m * (b - m) * x / ((a - 1 + m2) * (a + m2));
    d = 1 + aa * d; if (Math.abs(d) < FPMIN) d = FPMIN;
    c = 1 + aa / c; if (Math.abs(c) < FPMIN) c = FPMIN;
    d = 1 / d; h *= d * c;
    aa = -(a + m) * (a + b + m) * x / ((a + m2) * (a + 1 + m2));
    d = 1 + aa * d; if (Math.abs(d) < FPMIN) d = FPMIN;
    c = 1 + aa / c; if (Math.abs(c) < FPMIN) c = FPMIN;
    d = 1 / d;
    const delta = d * c;
    h *= delta;
    if (Math.abs(delta - 1) < EPS) break;
  }
  return h;
}

/** Regularized incomplete beta I_x(a, b). */
export function incompleteBeta(x, a, b) {
  if (x <= 0) return 0;
  if (x >= 1) return 1;
  const front = Math.exp(logGamma(a + b) - logGamma(a) - logGamma(b) + a * Math.log(x) + b * Math.log(1 - x));
  return x < (a + 1) / (a + b + 2)
    ? front * betaContinuedFraction(a, b, x) / a
    : 1 - front * betaContinuedFraction(b, a, 1 - x) / b;
}

/** Two-sided p-value of Student's t with df degrees of freedom. */
export function studentTTwoSidedP(t, df) {
  if (!Number.isFinite(t)) return 0;
  return incompleteBeta(df / (df + t * t), df / 2, 0.5);
}

/** Quantile of Student's t (e.g. p = 0.975 for a two-sided 95% interval). */
export function studentTQuantile(p, df) {
  if (p <= 0 || p >= 1) throw new RangeError("p must be in (0, 1)");
  if (p === 0.5) return 0;
  const target = p > 0.5 ? 2 * (1 - p) : 2 * p; // two-sided tail mass
  let low = 0;
  let high = 1000;
  for (let i = 0; i < 200; i += 1) {
    const mid = (low + high) / 2;
    if (studentTTwoSidedP(mid, df) > target) low = mid; else high = mid;
  }
  const value = (low + high) / 2;
  return p > 0.5 ? value : -value;
}

export function normalCdf(z) {
  // Abramowitz-Stegun 7.1.26 via erf, |error| < 1.5e-7
  const sign = z < 0 ? -1 : 1;
  const x = Math.abs(z) / Math.SQRT2;
  const t = 1 / (1 + 0.3275911 * x);
  const y = 1 - (((((1.061405429 * t - 1.453152027) * t) + 1.421413741) * t - 0.284496736) * t + 0.254829592) * t * Math.exp(-x * x);
  return 0.5 * (1 + sign * y);
}

// ---------- tests ----------
/** 95% CI half-width of a sample mean using the t distribution (n-1 df). */
export function tConfidenceHalfWidth(values, level = 0.95) {
  if (values.length < 2) return null;
  return studentTQuantile(1 - (1 - level) / 2, values.length - 1) * standardDeviation(values) / Math.sqrt(values.length);
}

/** Welch's unequal-variance t-test of mean(b) - mean(a). */
export function welchTTest(a, b, level = 0.95) {
  const ma = mean(a);
  const mb = mean(b);
  const va = standardDeviation(a) ** 2 / a.length;
  const vb = standardDeviation(b) ** 2 / b.length;
  const se = Math.sqrt(va + vb);
  const diff = mb - ma;
  if (se === 0) return { diff, t: diff === 0 ? 0 : Infinity, df: a.length + b.length - 2, p: diff === 0 ? 1 : 0, ciLow: diff, ciHigh: diff };
  const t = diff / se;
  const df = (va + vb) ** 2 / (va ** 2 / (a.length - 1) + vb ** 2 / (b.length - 1));
  const q = studentTQuantile(1 - (1 - level) / 2, df);
  return { diff, t, df, p: studentTTwoSidedP(t, df), ciLow: diff - q * se, ciHigh: diff + q * se };
}

/** Exact null distribution of U for sample sizes m, n (no ties) via dynamic programming. */
function exactUDistribution(m, n) {
  // counts[i][j][u] would be large; use the classic recurrence on (m, n) with memo.
  const memo = new Map();
  const count = (mm, nn, u) => {
    if (u < 0) return 0;
    if (mm === 0 || nn === 0) return u === 0 ? 1 : 0;
    const key = `${mm},${nn},${u}`;
    if (memo.has(key)) return memo.get(key);
    const value = count(mm - 1, nn, u - nn) + count(mm, nn - 1, u);
    memo.set(key, value);
    return value;
  };
  const max = m * n;
  const counts = Array.from({ length: max + 1 }, (_, u) => count(m, n, u));
  const total = counts.reduce((sum, value) => sum + value, 0);
  return counts.map((value) => value / total);
}

/**
 * Mann-Whitney U test (two-sided). Exact p-value when there are no ties and
 * m*n <= 400; otherwise normal approximation with tie and continuity correction.
 * Also returns Cliff's delta = P(b > a) - P(b < a).
 */
export function mannWhitneyU(a, b) {
  const m = a.length;
  const n = b.length;
  const pooled = [...a.map((value) => ({ value, group: 0 })), ...b.map((value) => ({ value, group: 1 }))].sort((x, y) => x.value - y.value);
  const ranks = new Array(pooled.length);
  let tieTerm = 0;
  for (let i = 0; i < pooled.length;) {
    let j = i;
    while (j + 1 < pooled.length && pooled[j + 1].value === pooled[i].value) j += 1;
    const rank = (i + j + 2) / 2;
    for (let k = i; k <= j; k += 1) ranks[k] = rank;
    const size = j - i + 1;
    tieTerm += size ** 3 - size;
    i = j + 1;
  }
  const rankSumB = pooled.reduce((sum, item, index) => sum + (item.group === 1 ? ranks[index] : 0), 0);
  const uB = rankSumB - n * (n + 1) / 2; // number of (a, b) pairs with b > a
  const cliffsDelta = (2 * uB) / (m * n) - 1;
  let p;
  let method;
  if (tieTerm === 0 && m * n <= 400) {
    const dist = exactUDistribution(m, n);
    const u = Math.min(uB, m * n - uB);
    p = Math.min(1, 2 * dist.slice(0, Math.floor(u) + 1).reduce((sum, value) => sum + value, 0));
    method = "exact";
  } else {
    const mu = m * n / 2;
    const sigma = Math.sqrt(m * n / 12 * ((m + n + 1) - tieTerm / ((m + n) * (m + n - 1))));
    const z = (Math.abs(uB - mu) - 0.5) / sigma;
    p = Math.min(1, 2 * (1 - normalCdf(z)));
    method = "normal";
  }
  return { u: uB, p, cliffsDelta, method };
}

/** Hedges' g (bias-corrected standardized mean difference of b - a). */
export function hedgesG(a, b) {
  const pooled = Math.sqrt(((a.length - 1) * standardDeviation(a) ** 2 + (b.length - 1) * standardDeviation(b) ** 2) / (a.length + b.length - 2));
  if (pooled === 0) return 0;
  const correction = 1 - 3 / (4 * (a.length + b.length) - 9);
  return ((mean(b) - mean(a)) / pooled) * correction;
}

export function effectSizeLabel(g) {
  const magnitude = Math.abs(g);
  if (magnitude < 0.2) return "negligible";
  if (magnitude < 0.5) return "small";
  if (magnitude < 0.8) return "medium";
  return "large";
}

/** Holm-Bonferroni step-down adjustment. Returns adjusted p-values in input order. */
export function holmAdjust(pValues) {
  const order = pValues.map((p, index) => ({ p, index })).sort((x, y) => x.p - y.p);
  const adjusted = new Array(pValues.length);
  let running = 0;
  order.forEach((item, rank) => {
    running = Math.max(running, Math.min(1, (pValues.length - rank) * item.p));
    adjusted[item.index] = running;
  });
  return adjusted;
}

function seededRandom(seed) {
  let state = seed >>> 0;
  return () => {
    state += 0x6d2b79f5;
    let value = state;
    value = Math.imul(value ^ (value >>> 15), value | 1);
    value ^= value + Math.imul(value ^ (value >>> 7), value | 61);
    return ((value ^ (value >>> 14)) >>> 0) / 4294967296;
  };
}

export function median(values) {
  const sorted = [...values].sort((x, y) => x - y);
  const middle = Math.floor(sorted.length / 2);
  return sorted.length % 2 ? sorted[middle] : (sorted[middle - 1] + sorted[middle]) / 2;
}

/** Percentile bootstrap CI of a statistic (default: median). */
export function bootstrapCi(values, { statistic = median, resamples = 10_000, level = 0.95, seed = 20260822 } = {}) {
  const random = seededRandom(seed);
  const estimates = new Array(resamples);
  for (let r = 0; r < resamples; r += 1) {
    const sample = Array.from({ length: values.length }, () => values[Math.floor(random() * values.length)]);
    estimates[r] = statistic(sample);
  }
  estimates.sort((x, y) => x - y);
  const alpha = (1 - level) / 2;
  return { estimate: statistic(values), low: estimates[Math.floor(alpha * resamples)], high: estimates[Math.ceil((1 - alpha) * resamples) - 1] };
}

/** Exact two-sided sign test: how many of n paired changes are positive. */
export function signTest(values) {
  const nonZero = values.filter((value) => value !== 0);
  const n = nonZero.length;
  const positives = nonZero.filter((value) => value > 0).length;
  const k = Math.min(positives, n - positives);
  let tail = 0;
  for (let i = 0; i <= k; i += 1) tail += Math.exp(logGamma(n + 1) - logGamma(i + 1) - logGamma(n - i + 1) - n * Math.LN2);
  return { positives, n, p: Math.min(1, 2 * tail) };
}

/** Exact Wilcoxon signed-rank test (two-sided), average ranks for ties in |value|. */
export function wilcoxonSignedRank(values) {
  const nonZero = values.filter((value) => value !== 0).map((value) => ({ value, magnitude: Math.abs(value) })).sort((a, b) => a.magnitude - b.magnitude);
  const n = nonZero.length;
  for (let i = 0; i < n;) {
    let j = i;
    while (j + 1 < n && nonZero[j + 1].magnitude === nonZero[i].magnitude) j += 1;
    for (let k = i; k <= j; k += 1) nonZero[k].rank = (i + j + 2) / 2;
    i = j + 1;
  }
  const wPlus = nonZero.filter((item) => item.value > 0).reduce((sum, item) => sum + item.rank, 0);
  const max = n * (n + 1) / 2;
  // Distribution of W+ under H0 with integer ranks 1..n (exact; ties make it approximate).
  let dist = new Array(max + 1).fill(0);
  dist[0] = 1;
  for (let r = 1; r <= n; r += 1) {
    const next = new Array(max + 1).fill(0);
    for (let s = 0; s <= max; s += 1) {
      if (!dist[s]) continue;
      next[s] += dist[s];
      if (s + r <= max) next[s + r] += dist[s];
    }
    dist = next;
  }
  const total = 2 ** n;
  const w = Math.min(wPlus, max - wPlus);
  let tail = 0;
  for (let s = 0; s <= Math.floor(w); s += 1) tail += dist[s] / total;
  return { wPlus, n, p: Math.min(1, 2 * tail) };
}

/**
 * Minimum detectable relative difference (percent of baseline mean) for a two-sided
 * Welch test with the observed variances, alpha and power (default 0.05 / 0.80).
 */
export function minimumDetectableEffectPercent(a, b, { alpha = 0.05, power = 0.8 } = {}) {
  const se = Math.sqrt(standardDeviation(a) ** 2 / a.length + standardDeviation(b) ** 2 / b.length);
  const df = a.length + b.length - 2;
  return 100 * (studentTQuantile(1 - alpha / 2, df) + studentTQuantile(power, df)) * se / mean(a);
}

/** Per-group sample size needed to detect a standardized effect d (normal approximation). */
export function requiredSampleSize(d, { alpha = 0.05, power = 0.8 } = {}) {
  const zAlpha = studentTQuantile(1 - alpha / 2, 1e6);
  const zBeta = studentTQuantile(power, 1e6);
  return Math.ceil(2 * ((zAlpha + zBeta) / d) ** 2);
}

/** Paired t-test on differences d = b - a (same blocks). */
export function pairedTTest(a, b, level = 0.95) {
  const d = b.map((value, index) => value - a[index]);
  const n = d.length;
  const md = mean(d);
  const sd = standardDeviation(d);
  const se = sd / Math.sqrt(n);
  const df = n - 1;
  const q = studentTQuantile(1 - (1 - level) / 2, df);
  const t = se === 0 ? (md === 0 ? 0 : Infinity) : md / se;
  return { meanDiff: md, t, df, p: studentTTwoSidedP(t, df), ciLow: md - q * se, ciHigh: md + q * se, dz: sd === 0 ? 0 : md / sd };
}
