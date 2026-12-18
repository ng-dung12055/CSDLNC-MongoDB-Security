import { spawnSync } from "node:child_process";
import { fileURLToPath } from "node:url";
import path from "node:path";
import { ALL_CONFIGS, CONFIGS, composeFile, containerName, normalizeConfig, projectName, rootDir } from "./lib/config.mjs";
import { ensureLabEnv } from "./setup-env.mjs";
import { ensureLabCertificates } from "./certs/generate-certs.mjs";

function run(executable, args, { capture = false, allowFailure = false } = {}) {
  const result = spawnSync(executable, args, {
    cwd: rootDir,
    encoding: "utf8",
    stdio: capture ? "pipe" : "inherit"
  });
  if (result.status !== 0 && !allowFailure) {
    throw new Error(`${executable} ${args.join(" ")} failed with exit code ${result.status}: ${result.stderr ?? ""}`);
  }
  return result;
}

export function assertDockerReady() {
  const result = run("docker", ["info", "--format", "{{.ServerVersion}}"], { capture: true, allowFailure: true });
  if (result.status !== 0 || !result.stdout.trim()) {
    throw new Error("Docker Engine is not ready. Start Docker Desktop/Engine, then retry.");
  }
  return result.stdout.trim();
}

function composeArgs(config, ...args) {
  return ["compose", "-f", composeFile(config), "-p", projectName(config), ...args];
}

export function stopConfig(config, { volumes = false } = {}) {
  const args = ["down", "--remove-orphans"];
  if (volumes) args.push("--volumes");
  run("docker", composeArgs(config, ...args), { allowFailure: true });
}

export function stopAll({ except, volumes = false } = {}) {
  for (const candidate of ALL_CONFIGS) {
    if (candidate !== except) stopConfig(candidate, { volumes });
  }
}

export function startConfig(configInput, { fresh = false } = {}) {
  const config = normalizeConfig(configInput);
  ensureLabEnv();
  if (CONFIGS[config].tls || CONFIGS[config].encryption) ensureLabCertificates();
  assertDockerReady();
  stopAll({ except: config });
  if (fresh) stopConfig(config, { volumes: true });
  run("docker", composeArgs(config, "up", "-d", "--wait"));
  return { config, container: containerName(config) };
}

export function configStatus(configInput) {
  const config = normalizeConfig(configInput);
  return run("docker", composeArgs(config, "ps", "--format", "json"), { capture: true, allowFailure: true }).stdout;
}

function main() {
  const action = String(process.argv[2] ?? "status").toLowerCase();
  const configArg = process.argv[3];
  const fresh = process.argv.includes("--fresh");
  if (action === "up") {
    const config = normalizeConfig(configArg ?? "C4");
    const result = startConfig(config, { fresh });
    console.log(`${result.config} is healthy in container ${result.container}.`);
  } else if (action === "down") {
    if (configArg) stopConfig(normalizeConfig(configArg), { volumes: process.argv.includes("--volumes") });
    else stopAll({ volumes: process.argv.includes("--volumes") });
  } else if (action === "status") {
    if (configArg) console.log(configStatus(configArg));
    else for (const config of ALL_CONFIGS) console.log(config, configStatus(config));
  } else {
    throw new Error(`Unknown lab action '${action}'. Use up, down, or status.`);
  }
}

if (path.resolve(process.argv[1] ?? "") === fileURLToPath(import.meta.url)) {
  try {
    main();
  } catch (error) {
    console.error(error.message);
    process.exitCode = 1;
  }
}

