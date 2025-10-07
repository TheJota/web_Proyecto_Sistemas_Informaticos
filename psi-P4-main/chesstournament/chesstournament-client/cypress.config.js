import { defineConfig } from "cypress";

export default defineConfig({
  e2e: {
    setupNodeEvents(on, config) {
      // implement node event listeners here
    },
    defaultCommandTimeout: 10000, // 10 seconds
    // append baseUrl to all URL used in the tests
    baseUrl: "http://localhost:5173",
    //specPattern: "cypress/e2e/**/*.{js,jsx,ts,tsx}",
  },
  // centralize some variables as username and password
  // use them in the test with "Cypress.env('username')"
  env: {
    username: "y",
    password: "y",
    python: "/home/sofia/Documentos/UAM/3CURSO/2CUATRI/PSI/p4_venv/bin/python",
    manage: "/home/sofia/Documentos/UAM/3CURSO/2CUATRI/PSI/psi-P4/chesstournament/manage.py",
  },
});
