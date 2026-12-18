import { ObjectId } from "mongodb";

export function mulberry32(seed) {
  let state = seed >>> 0;
  return function random() {
    state += 0x6d2b79f5;
    let value = state;
    value = Math.imul(value ^ (value >>> 15), value | 1);
    value ^= value + Math.imul(value ^ (value >>> 7), value | 61);
    return ((value ^ (value >>> 14)) >>> 0) / 4294967296;
  };
}

export function employeeObjectId(index) {
  return new ObjectId(index.toString(16).padStart(24, "0"));
}

export function employeeCode(index) {
  return `EMP${String(index).padStart(6, "0")}`;
}

export function createEmployee(index, random) {
  const departmentNumber = ((index - 1) % 20) + 1;
  const salaryBand = Math.floor(random() * 20);
  return {
    _id: employeeObjectId(index),
    employeeCode: employeeCode(index),
    fullName: `Nhan Vien Gia Lap ${String(index).padStart(6, "0")}`,
    departmentId: `DEP${String(departmentNumber).padStart(3, "0")}`,
    email: `employee${String(index).padStart(6, "0")}@example.invalid`,
    citizenId: `SYN-CID-${String(index).padStart(8, "0")}`,
    phone: `SYN-PHONE-${String(index).padStart(8, "0")}`,
    salary: 15_000_000 + salaryBand * 1_000_000,
    bankAccount: `SYN-BANK-${String(index).padStart(10, "0")}`,
    active: index % 17 !== 0,
    createdAt: new Date(Date.UTC(2024, 0, 1) + index * 60_000)
  };
}

export function benchmarkInsertDocument(index, random, prefix = "BENCH") {
  const employee = createEmployee(index, random);
  return {
    ...employee,
    _id: new ObjectId(),
    employeeCode: `${prefix}-${String(index).padStart(8, "0")}`,
    benchmarkDocument: true
  };
}

