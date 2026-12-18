import { execFile } from "node:child_process";
import { promisify } from "node:util";

const execFileAsync = promisify(execFile);

function parseBytes(input) {
  const match = String(input).trim().match(/^([\d.]+)\s*([kmgt]?i?b)$/i);
  if (!match) return null;
  const value = Number(match[1]);
  const unit = match[2].toLowerCase();
  const factors = { b: 1, kb: 1e3, kib: 1024, mb: 1e6, mib: 1024 ** 2, gb: 1e9, gib: 1024 ** 3, tb: 1e12, tib: 1024 ** 4 };
  return value * factors[unit];
}

async function sampleContainer(containerName) {
  const { stdout } = await execFileAsync("docker", ["stats", "--no-stream", "--format", "{{json .}}", containerName], { windowsHide: true });
  const raw = JSON.parse(stdout.trim());
  const memoryUsedText = String(raw.MemUsage ?? "").split("/")[0].trim();
  return {
    timestamp: new Date().toISOString(),
    cpuPercent: Number(String(raw.CPUPerc ?? "0").replace("%", "")),
    memoryBytes: parseBytes(memoryUsedText),
    memoryPercent: Number(String(raw.MemPerc ?? "0").replace("%", "")),
    blockIo: raw.BlockIO ?? null,
    netIo: raw.NetIO ?? null,
    pids: Number(raw.PIDs ?? 0)
  };
}

export async function startResourceSampler(containerName, intervalMs = 500) {
  const samples = [];
  const errors = [];
  const inFlight = new Set();
  let stopped = false;

  const takeSample = () => {
    if (stopped) return;
    const promise = sampleContainer(containerName)
      .then((sample) => samples.push(sample))
      .catch((error) => errors.push({ timestamp: new Date().toISOString(), message: error.message }))
      .finally(() => inFlight.delete(promise));
    inFlight.add(promise);
  };

  takeSample();
  const timer = setInterval(takeSample, intervalMs);
  timer.unref();

  return {
    samples,
    errors,
    async stop() {
      stopped = true;
      clearInterval(timer);
      await Promise.allSettled([...inFlight]);
      if (samples.length === 0) {
        try {
          samples.push(await sampleContainer(containerName));
        } catch (error) {
          errors.push({ timestamp: new Date().toISOString(), message: error.message });
        }
      }
      return { samples, errors };
    }
  };
}

