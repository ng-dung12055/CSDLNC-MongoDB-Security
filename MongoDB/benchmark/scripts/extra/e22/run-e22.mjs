// E22 runner: fresh C5 + seed (project libraries, as in every earlier run), then the decrypt scan in two
// separate processes, one per isolated library set, then tear down. Writes only benchmark/extension/e22/.
// Run from MongoDB/:  node benchmark/scripts/extra/e22/run-e22.mjs
import { execFileSync } from "node:child_process";
import path from "node:path";
import { rootDir } from "../../../../scripts/lib/config.mjs";
import { startConfig, stopConfig } from "../../../../scripts/lab.mjs";
import { seedDatabase } from "../../../../scripts/seed/seed.mjs";

const OUT = path.join(rootDir, "benchmark", "extension", "e22");
const HERE = path.join(rootDir, "benchmark", "scripts", "extra", "e22");

startConfig("C5", { fresh: true });
try {
  const dataset = await seedDatabase("C5", { outputDir: path.join(OUT, "datasets") });
  console.log(`seeded ${dataset.logicalDatasetSha256}`);
  for (const version of ["7.2.1", "7.2.2"]) {
    execFileSync(process.execPath, [
      path.join(HERE, "scan-e22.mjs"),
      `--lib=${path.join(HERE, `lib-${version}`)}`,
      `--out=${path.join(OUT, `decrypt-scan-${version}.json`)}`
    ], { cwd: rootDir, stdio: "inherit" });
  }
} finally {
  stopConfig("C5", { volumes: true });
}
