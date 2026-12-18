import { execFileSync } from "node:child_process";
import { mkdir, readFile, writeFile } from "node:fs/promises";
import os from "node:os";
import { fileURLToPath } from "node:url";
import path from "node:path";
import { MongoClient } from "mongodb";
import { connectionSettings, containerName, normalizeConfig, projectName, rootDir } from "../../scripts/lib/config.mjs";

function exec(command, args) {
  return execFileSync(command, args, { cwd: rootDir, encoding: "utf8", windowsHide: true }).trim();
}

function hostDetails() {
  const fallback = {
    os: `${os.type()} ${os.release()}`,
    platform: os.platform(),
    architecture: os.arch(),
    cpuModel: os.cpus()[0]?.model ?? "unknown",
    physicalCoreCount: null,
    logicalCoreCount: os.cpus().length,
    totalRamBytes: os.totalmem(),
    totalRamGiB: Number((os.totalmem() / 1024 ** 3).toFixed(3))
  };
  if (process.platform !== "win32") return fallback;
  try {
    const processor = JSON.parse(exec("powershell", ["-NoProfile", "-Command", "Get-CimInstance Win32_Processor | Select-Object -First 1 Name,NumberOfCores,NumberOfLogicalProcessors | ConvertTo-Json -Compress"]));
    const operatingSystem = JSON.parse(exec("powershell", ["-NoProfile", "-Command", "Get-CimInstance Win32_OperatingSystem | Select-Object Caption,Version,OSArchitecture | ConvertTo-Json -Compress"]));
    return {
      ...fallback,
      os: `${operatingSystem.Caption} ${operatingSystem.Version}`,
      osArchitecture: operatingSystem.OSArchitecture,
      cpuModel: String(processor.Name).trim(),
      physicalCoreCount: processor.NumberOfCores,
      logicalCoreCount: processor.NumberOfLogicalProcessors
    };
  } catch {
    return fallback;
  }
}

export async function captureEnvironment(configInput, { outputDir } = {}) {
  const config = normalizeConfig(configInput);
  const settings = connectionSettings(config, "root", { serverSelectionTimeoutMS: 10_000 });
  const client = new MongoClient(settings.uri, settings.options);
  try {
    await client.connect();
    const buildInfo = await client.db("admin").command({ buildInfo: 1 });
    const dockerVersion = JSON.parse(exec("docker", ["version", "--format", "{{json .}}"]));
    const container = JSON.parse(exec("docker", ["inspect", containerName(config)]))[0];
    const network = JSON.parse(exec("docker", ["network", "inspect", `${projectName(config)}_secure-lab`]))[0];
    const packageJson = JSON.parse(await readFile(path.join(rootDir, "package.json"), "utf8"));
    const evidence = {
      capturedAt: new Date().toISOString(),
      host: hostDetails(),
      runtimes: {
        node: process.version,
        v8: process.versions.v8,
        mongodbNodeDriver: packageJson.dependencies.mongodb,
        mongodbClientEncryption: packageJson.dependencies["mongodb-client-encryption"],
        dockerClient: dockerVersion.Client?.Version ?? null,
        dockerServer: dockerVersion.Server?.Version ?? null,
        dockerCompose: exec("docker", ["compose", "version", "--short"]),
        mongosh: exec("docker", ["exec", containerName(config), "mongosh", "--version"]),
        mongodbServer: buildInfo.version,
        mongodbGitVersion: buildInfo.gitVersion
      },
      lab: {
        config,
        mongoImage: container.Config.Image,
        mongoImageId: container.Image,
        containerCpuLimit: container.HostConfig.NanoCpus / 1e9,
        containerMemoryLimitBytes: container.HostConfig.Memory,
        hostPortBindings: container.HostConfig.PortBindings,
        dockerNetwork: network.Name,
        dockerNetworkInternal: network.Internal,
        tlsCertificateValidationDisabled: false,
        database: "secure_hr_db",
        indexes: ["_id_", "ux_employeeCode {employeeCode:1} unique", "ix_departmentId {departmentId:1}"],
        datasetSize: Number(process.env.DATASET_SIZE ?? 10_000),
        datasetSeed: Number(process.env.DATASET_SEED ?? 20_260_822),
        benchmarkRepetitions: Number(process.env.BENCHMARK_REPETITIONS ?? 10),
        benchmarkOperations: Number(process.env.BENCHMARK_OPERATIONS ?? 1000),
        concurrencyLevels: String(process.env.BENCHMARK_CONCURRENCY_LEVELS ?? "1,5,10,20").split(",").map(Number),
        resourceSampleIntervalMs: Number(process.env.RESOURCE_SAMPLE_INTERVAL_MS ?? 500)
      }
    };
    const outputDirectory = outputDir ?? path.join(rootDir, "benchmark", "evidence");
    await mkdir(outputDirectory, { recursive: true });
    await writeFile(path.join(outputDirectory, `environment-${config}.json`), `${JSON.stringify(evidence, null, 2)}\n`, "utf8");
    return evidence;
  } finally {
    await client.close();
  }
}

if (path.resolve(process.argv[1] ?? "") === fileURLToPath(import.meta.url)) {
  captureEnvironment(process.argv[2] ?? "C0").then((evidence) => console.log(JSON.stringify(evidence, null, 2))).catch((error) => {
    console.error(error);
    process.exitCode = 1;
  });
}
