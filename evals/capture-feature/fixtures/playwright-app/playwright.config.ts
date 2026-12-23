import { defineConfig } from "@playwright/test";

export default defineConfig({
  testDir: "tests",
  use: { baseURL: "http://localhost:4300" },
  webServer: { command: "npx serve -l 4300 public", port: 4300, reuseExistingServer: true },
});
