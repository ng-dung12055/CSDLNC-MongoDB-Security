import { runConfiguration } from "./run-config.mjs";
import { generateSummary } from "./summarize.mjs";
import { runSecurityTests } from "../../scripts/security/run-security-tests.mjs";
import { generateCharts } from "./generate-charts.mjs";
import { generateChapter5 } from "./generate-chapter5.mjs";

async function main() {
  for (const config of ["C0", "C1", "C2", "C3", "C4"]) {
    await runConfiguration(config, { fresh: true });
  }
  await runSecurityTests("C4");
  await generateSummary();
  await generateCharts();
  await generateChapter5();
}

main().catch((error) => {
  console.error(error);
  process.exitCode = 1;
});

