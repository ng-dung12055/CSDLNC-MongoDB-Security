import { randomBytes } from "node:crypto";
import { chmodSync, existsSync, mkdirSync, readFileSync, writeFileSync } from "node:fs";
import { spawnSync } from "node:child_process";
import { fileURLToPath } from "node:url";
import path from "node:path";

const rootDir = path.resolve(path.dirname(fileURLToPath(import.meta.url)), "../..");
const certDir = path.join(rootDir, "certs", "generated");
const keyDir = path.join(rootDir, "keys", "generated");

function findOpenSsl() {
  const candidates = [
    process.env.OPENSSL_BIN,
    "openssl",
    process.platform === "win32" ? "C:\\Program Files\\Git\\usr\\bin\\openssl.exe" : null
  ].filter(Boolean);

  for (const executable of candidates) {
    const result = spawnSync(executable, ["version"], { encoding: "utf8" });
    if (result.status === 0) return executable;
  }
  throw new Error("OpenSSL was not found. Set OPENSSL_BIN or install OpenSSL/Git for Windows.");
}

function run(executable, args) {
  const result = spawnSync(executable, args, { cwd: certDir, encoding: "utf8" });
  if (result.status !== 0) {
    throw new Error(`OpenSSL failed (${args.join(" ")}): ${result.stderr || result.stdout}`);
  }
}

function restrict(pathname) {
  try {
    chmodSync(pathname, 0o600);
  } catch {
    // Windows bind mounts do not preserve POSIX modes; repository exclusion remains the primary control.
  }
}

export function ensureLabCertificates({ force = false } = {}) {
  mkdirSync(certDir, { recursive: true });
  mkdirSync(keyDir, { recursive: true });

  const required = ["ca.crt", "server.crt", "server.key", "server.pem"];
  const complete = required.every((name) => existsSync(path.join(certDir, name)));
  const masterKeyPath = path.join(keyDir, "local-master-key.bin");
  if (complete && existsSync(masterKeyPath) && !force) {
    return { certDir, masterKeyPath, created: false };
  }

  const openssl = findOpenSsl();
  const caConfig = `[req]\n` +
    `prompt = no\n` +
    `distinguished_name = dn\n` +
    `x509_extensions = ca_ext\n` +
    `[dn]\n` +
    `CN = MongoDB Security Local Lab CA\n` +
    `[ca_ext]\n` +
    `basicConstraints = critical,CA:TRUE,pathlen:0\n` +
    `keyUsage = critical,keyCertSign,cRLSign\n` +
    `subjectKeyIdentifier = hash\n`;
  const serverConfig = `[req]\n` +
    `prompt = no\n` +
    `distinguished_name = dn\n` +
    `req_extensions = server_ext\n` +
    `[dn]\n` +
    `CN = mongodb\n` +
    `[server_ext]\n` +
    `basicConstraints = critical,CA:FALSE\n` +
    `keyUsage = critical,digitalSignature,keyEncipherment\n` +
    `extendedKeyUsage = serverAuth\n` +
    `subjectAltName = @alt_names\n` +
    `[alt_names]\n` +
    `DNS.1 = mongodb\n` +
    `DNS.2 = localhost\n` +
    `IP.1 = 127.0.0.1\n`;

  writeFileSync(path.join(certDir, "ca.cnf"), caConfig, "utf8");
  writeFileSync(path.join(certDir, "server.cnf"), serverConfig, "utf8");

  run(openssl, ["req", "-x509", "-newkey", "rsa:3072", "-sha256", "-nodes", "-days", "3650", "-config", "ca.cnf", "-keyout", "ca.key", "-out", "ca.crt"]);
  run(openssl, ["req", "-new", "-newkey", "rsa:3072", "-sha256", "-nodes", "-config", "server.cnf", "-keyout", "server.key", "-out", "server.csr"]);
  run(openssl, ["x509", "-req", "-in", "server.csr", "-CA", "ca.crt", "-CAkey", "ca.key", "-CAcreateserial", "-days", "825", "-sha256", "-extfile", "server.cnf", "-extensions", "server_ext", "-out", "server.crt"]);

  writeFileSync(
    path.join(certDir, "server.pem"),
    Buffer.concat([readFileSync(path.join(certDir, "server.crt")), Buffer.from("\n"), readFileSync(path.join(certDir, "server.key"))])
  );
  writeFileSync(masterKeyPath, randomBytes(96), { mode: 0o600 });

  for (const file of ["ca.key", "server.key", "server.pem"]) restrict(path.join(certDir, file));
  restrict(masterKeyPath);
  return { certDir, masterKeyPath, created: true, openssl };
}

if (path.resolve(process.argv[1] ?? "") === fileURLToPath(import.meta.url)) {
  const result = ensureLabCertificates({ force: process.argv.includes("--force") });
  console.log(result.created
    ? `Created lab-only CA/server certificate and 96-byte local master key in ignored directories.`
    : `Lab certificates and local master key already exist; unchanged.`);
}


/**
 * Replica-set material (extension E5): a member certificate signed by the same lab CA
 * with SANs for every member hostname and both serverAuth/clientAuth EKUs (members
 * present it to each other over TLS), plus the shared keyFile for internal auth.
 */
export function ensureReplicaSetMaterial({ force = false } = {}) {
  ensureLabCertificates();
  const pem = path.join(certDir, "rs.pem");
  const keyFile = path.join(keyDir, "rs-keyfile");
  if (existsSync(pem) && existsSync(keyFile) && !force) return { pem, keyFile, created: false };
  const openssl = findOpenSsl();
  const config = `[req]\nprompt = no\ndistinguished_name = dn\nreq_extensions = member_ext\n[dn]\nCN = rs0-member\n[member_ext]\n` +
    `basicConstraints = critical,CA:FALSE\nkeyUsage = critical,digitalSignature,keyEncipherment\nextendedKeyUsage = serverAuth,clientAuth\n` +
    `subjectAltName = @alt_names\n[alt_names]\nDNS.1 = mongo1\nDNS.2 = mongo2\nDNS.3 = mongo3\nDNS.4 = localhost\nIP.1 = 127.0.0.1\n`;
  writeFileSync(path.join(certDir, "rs.cnf"), config, "utf8");
  run(openssl, ["req", "-new", "-newkey", "rsa:3072", "-sha256", "-nodes", "-config", "rs.cnf", "-keyout", "rs.key", "-out", "rs.csr"]);
  run(openssl, ["x509", "-req", "-in", "rs.csr", "-CA", "ca.crt", "-CAkey", "ca.key", "-CAcreateserial", "-days", "825", "-sha256", "-extfile", "rs.cnf", "-extensions", "member_ext", "-out", "rs.crt"]);
  writeFileSync(pem, Buffer.concat([readFileSync(path.join(certDir, "rs.crt")), Buffer.from("\n"), readFileSync(path.join(certDir, "rs.key"))]));
  // keyFile: base64 alphabet only, 6-1024 chars (MongoDB requirement).
  writeFileSync(keyFile, randomBytes(756).toString("base64"), { mode: 0o600 });
  for (const file of [pem, path.join(certDir, "rs.key"), keyFile]) restrict(file);
  return { pem, keyFile, created: true };
}
