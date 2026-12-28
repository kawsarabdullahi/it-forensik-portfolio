// Databasinställningar läses från miljövariabler (.env) i stället för att
// skrivas in i koden. Inga lösenord ska finnas i versionshanteringen.
require("dotenv").config();

const base = {
  dialect: process.env.DB_DIALECT || "sqlite",
  logging: false,
};

const config =
  base.dialect === "sqlite"
    ? { ...base, storage: process.env.DB_STORAGE || "lab.sqlite" }
    : {
        ...base,
        host: process.env.DB_HOST || "127.0.0.1",
        database: process.env.DB_NAME,
        username: process.env.DB_USER,
        password: process.env.DB_PASSWORD,
      };

module.exports = {
  development: config,
  test: config,
  production: config,
};
