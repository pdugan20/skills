import { readFileSync } from "node:fs";

function loadConfig() {
  try {
    return JSON.parse(readFileSync(process.env.FLAGS_FILE ?? "flags.json", "utf8"));
  } catch {
    return null;
  }
}

const config = loadConfig();

export function isEnabled(flag) {
  if (!config) {
    return true;
  }
  return config.flags?.[flag] === true;
}
