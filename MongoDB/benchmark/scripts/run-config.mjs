import { fileURLToPath } from "node:url";
import path from "node:path";
import { normalizeConfig } from "../../scripts/lib/config.mjs";
import { startConfig } from "../../scripts/lab.mjs";
import { seedDatabase } from "../../scripts/seed/seed.mjs";
import { captureEnvironment } from "./capture-environment.mjs";
import { runBenchmark } from "./run-benchmark.mjs";

export async function runConfiguration(configInput, options = {}) {
  const config = normalizeConfig(configInput);
  if (!options.noStart) startConfig(config, { fresh: options.fresh ?? true });
  const metadata = options.noSeed ? null : await seedDatabase(config, options);
  const environment = await captureEnvironment(config);
  await runBenchmark(config, options);
  return { config, metadata, environment };
}

if (path.resolve(process.argv[1] ?? "") === fileURLToPath(import.meta.url)) {
  const config = normalizeConfig(process.argv[2] ?? "C0");
  runConfiguration(config, {
    noStart: process.argv.includes("--no-start"),
    noSeed: process.argv.includes("--no-seed"),
    fresh: !process.argv.includes("--reuse-volume")
  }).catch((error) => {
    console.error(error);
    process.exitCode = 1;
  });
}

