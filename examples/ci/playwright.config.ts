import { defineConfig, devices } from "@playwright/test";

const baseURL = "http://127.0.0.1:4173";

export default defineConfig({
  testDir: "./tests",
  forbidOnly: true,
  retries: 0,
  workers: 1,
  reporter: [["junit", { outputFile: process.env.QA_JUNIT_OUTPUT ?? ".evidence/junit.xml" }]],
  outputDir: ".evidence/playwright",
  use: { ...devices["Desktop Chrome"], baseURL },
  webServer: { command: "node app/server.mjs", url: baseURL, reuseExistingServer: false },
});
