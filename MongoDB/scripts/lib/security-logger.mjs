import { createHash, randomUUID } from "node:crypto";
import { appendFile, mkdir, readFile } from "node:fs/promises";
import path from "node:path";
import { rootDir } from "./config.mjs";

export const securityLogPath = path.join(rootDir, "logs", "security-events.jsonl");

function cleanText(value, fallback = "unknown") {
  const text = String(value ?? fallback).replace(/[\r\n\t]/g, " ");
  return text.length > 300 ? `${text.slice(0, 297)}...` : text;
}

export function hashIdentifier(value) {
  return createHash("sha256").update(String(value)).digest("hex").slice(0, 16);
}

export async function logSecurityEvent({ user, role, operation, resource, status, reason, requestId }) {
  const event = {
    timestamp: new Date().toISOString(),
    user: cleanText(user),
    role: cleanText(role),
    operation: cleanText(operation),
    resource: cleanText(resource),
    status: cleanText(status),
    reason: cleanText(reason),
    requestId: cleanText(requestId ?? randomUUID())
  };
  await mkdir(path.dirname(securityLogPath), { recursive: true });
  await appendFile(securityLogPath, `${JSON.stringify(event)}\n`, "utf8");
  return event;
}

export async function readSecurityEvents() {
  try {
    const content = await readFile(securityLogPath, "utf8");
    return content.split(/\r?\n/).filter(Boolean).map((line) => JSON.parse(line));
  } catch (error) {
    if (error.code === "ENOENT") return [];
    throw error;
  }
}

