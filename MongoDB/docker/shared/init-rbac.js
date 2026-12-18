/* global db */

const required = [
  "MONGO_APP_USERNAME",
  "MONGO_APP_PASSWORD",
  "MONGO_HR_MANAGER_PASSWORD",
  "MONGO_HR_STAFF_PASSWORD",
  "MONGO_AUDITOR_PASSWORD",
  "MONGO_SYSTEM_ADMIN_PASSWORD"
];

for (const name of required) {
  if (!process.env[name] || process.env[name].startsWith("CHANGE_ME")) {
    throw new Error(`Missing generated lab secret: ${name}`);
  }
}

const adminDb = db.getSiblingDB("admin");
const secureDb = db.getSiblingDB("secure_hr_db");
const businessCrud = ["find", "insert", "update", "remove"];

adminDb.createRole({
  role: "system_admin",
  privileges: [],
  roles: [
    { role: "userAdmin", db: "secure_hr_db" },
    { role: "dbAdmin", db: "secure_hr_db" },
    { role: "readWrite", db: "secure_hr_db" }
  ]
});

// C5 (hardened): human roles that must not see citizenId/salary/bankAccount read the
// projection view employees_directory instead of the base collection. C2-C4 keep the
// original privilege sets so the published benchmark remains reproducible.
const hardened = process.env.LAB_CONFIG === "C5";
const encrypted = process.env.LAB_CONFIG === "C4" || hardened;
const keyVaultRead = { resource: { db: "encryption", collection: "__keyVault" }, actions: ["find"] };
const directory = { resource: { db: "secure_hr_db", collection: "employees_directory" }, actions: ["find"] };

adminDb.createRole({
  role: "hr_manager",
  privileges: [
    ...["employees", "salaries", "contracts", "confidential_documents"].map((collection) => ({
      resource: { db: "secure_hr_db", collection },
      actions: businessCrud
    })),
    {
      resource: { db: "secure_hr_db", collection: "departments" },
      actions: ["find"]
    },
    // Only C5 lets the manager decrypt (DB privilege on the key vault + possession of the KMS key).
    ...(hardened ? [keyVaultRead, directory] : [])
  ],
  roles: []
});

adminDb.createRole({
  role: "hr_staff",
  privileges: hardened
    ? [
        // C5 (revised 17/12/2026): no insert/update on the base employees collection.
        // hr_staff cannot read the key vault, so it can never produce valid ciphertext;
        // the write grant only allowed forging, overwriting or swapping sensitive
        // ciphertext (write probes WP1-WP3). Writes go through hr_manager or the app.
        directory,
        { resource: { db: "secure_hr_db", collection: "departments" }, actions: ["find"] }
      ]
    : [
        {
          resource: { db: "secure_hr_db", collection: "employees" },
          actions: ["find", "insert", "update"]
        },
        {
          resource: { db: "secure_hr_db", collection: "departments" },
          actions: ["find"]
        }
      ],
  roles: []
});

adminDb.createRole({
  role: "auditor",
  privileges: [
    ...(hardened ? [directory] : []),
    ...[...(hardened ? [] : ["employees"]), "departments", "contracts", "application_logs", "security_events"].map((collection) => ({
      resource: { db: "secure_hr_db", collection },
      actions: ["find"]
    }))
  ],
  roles: []
});

const applicationPrivileges = [
  {
    resource: { db: "secure_hr_db", collection: "employees" },
    actions: businessCrud
  },
  {
    resource: { db: "secure_hr_db", collection: "departments" },
    actions: ["find"]
  },
  {
    resource: { db: "secure_hr_db", collection: "security_events" },
    actions: ["insert"]
  }
];

if (encrypted) {
  applicationPrivileges.push(keyVaultRead);
}

adminDb.createRole({
  role: "application_user",
  privileges: applicationPrivileges,
  roles: []
});

const users = [
  ["system_admin", process.env.MONGO_SYSTEM_ADMIN_PASSWORD, "system_admin"],
  ["hr_manager", process.env.MONGO_HR_MANAGER_PASSWORD, "hr_manager"],
  ["hr_staff", process.env.MONGO_HR_STAFF_PASSWORD, "hr_staff"],
  ["auditor", process.env.MONGO_AUDITOR_PASSWORD, "auditor"],
  [process.env.MONGO_APP_USERNAME, process.env.MONGO_APP_PASSWORD, "application_user"]
];

for (const [user, pwd, role] of users) {
  secureDb.createUser({
    user,
    pwd,
    mechanisms: ["SCRAM-SHA-256"],
    roles: [{ role, db: "admin" }]
  });
}

print(`${process.env.LAB_CONFIG} custom RBAC roles and users created.`);

