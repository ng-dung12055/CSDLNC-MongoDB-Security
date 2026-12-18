// Shared helpers for the write-path probes (run-c5-write-probes.mjs, run-c5-privileged-write-probes.mjs)
// and the decrypt pass-through scan (scan-decrypt-passthrough.mjs).
import { randomBytes } from "node:crypto";
import os from "node:os";
import { Binary, ObjectId } from "mongodb";
import { MongoCrypt } from "mongodb-client-encryption";

// Server error codes that mean "the server refused the operation", with the layer that refused it.
export const REFUSAL_CODES = { 13: "RBAC (Unauthorized)", 121: "$jsonSchema (DocumentValidationFailure)", 166: "view (CommandNotSupportedOnView)" };

export function scrub(value) {
  let text = String(value ?? "");
  for (const name of Object.keys(process.env).filter((key) => /PASSWORD|SECRET|TOKEN|KEY/.test(key))) {
    const secret = process.env[name];
    if (secret && secret.length >= 6) text = text.replaceAll(secret, "[REDACTED]");
  }
  return text.slice(0, 400);
}

export async function attempt(operation) {
  try {
    return { ok: true, value: await operation() };
  } catch (error) {
    const code = error.code ?? error.writeErrors?.[0]?.code ?? error.errorResponse?.code ?? null;
    return { ok: false, code, error: scrub(error.errmsg ?? error.message) };
  }
}

// ACCEPTED: the server executed it. REJECTED: refused with a code in REFUSAL_CODES. ERROR: anything else (inconclusive).
export function outcomeOf(result, applied = () => true) {
  if (result.ok) return applied(result.value) ? "ACCEPTED" : "NOT_APPLIED";
  return Object.hasOwn(REFUSAL_CODES, result.code) ? "REJECTED" : "ERROR";
}

export function failureDetail(result) {
  const layer = REFUSAL_CODES[result.code];
  return `${layer ? `Rejected by ${layer}` : "Error"} (code ${result.code}): ${result.error}`;
}

// 96 bytes, first byte 0xFF: not one of the 11 first bytes that libmongocrypt 1.20.1 rejected in the
// decrypt scan (0 is the FLE1 intent-to-encrypt marking). firstByte can be overridden.
export function forgedCiphertext({ subtype = 6, firstByte = 0xff } = {}) {
  const bytes = randomBytes(96);
  bytes[0] = firstByte;
  return new Binary(bytes, subtype);
}

export function canaryDocument(prefix, suffix) {
  return {
    _id: new ObjectId(),
    employeeCode: `${prefix}-${suffix}`,
    fullName: `Write Probe ${suffix}`,
    departmentId: "DEP001",
    email: `wprobe-${suffix.toLowerCase()}@example.invalid`,
    phone: "SYN-PHONE-WPROBE",
    citizenId: `SYN-CID-WPROBE-${suffix}`,
    salary: 12_345_678,
    bankAccount: `SYN-BANK-WPROBE-${suffix}`,
    active: true,
    createdAt: new Date()
  };
}

// Host identification without the machine name (the hostname can contain personal data).
export function hostInfo() {
  return {
    cpuModel: os.cpus()[0]?.model?.trim() ?? null,
    logicalCpus: os.cpus().length,
    totalRamGiB: Math.round((os.totalmem() / 2 ** 30) * 1000) / 1000,
    platform: `${os.platform()} ${os.release()}`,
    node: process.version,
    libmongocrypt: MongoCrypt.libmongocryptVersion
  };
}

export function describeDecrypt(decrypt, who, label) {
  if (!decrypt.ok) return ` ${who} decrypt of ${label} threw: ${decrypt.error}`;
  if (decrypt.value instanceof Binary) return ` ${who} decrypt of ${label} raised no error but returned the BinData unchanged (subtype ${decrypt.value.sub_type}).`;
  return ` ${who} decrypt of ${label} returned a ${typeof decrypt.value}.`;
}
