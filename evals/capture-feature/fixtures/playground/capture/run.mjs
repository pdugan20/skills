// Records a review bundle for one registered recipe. Usage: npm run capture -- <recipe-id>
import { execFileSync, spawn } from "node:child_process";
import { mkdir, rename, writeFile } from "node:fs/promises";
import path from "node:path";
import { chromium } from "@playwright/test";
import { recipes } from "./recipes/index.mjs";

const PROTOTYPE_ORIGIN = "https://playground.dispatch.example";
const id = process.argv[2];
const recipe = recipes[id];
if (!recipe) {
  console.error("Unknown recipe " + id + ". Known: " + Object.keys(recipes).join(", "));
  process.exit(2);
}

const out = path.join("captures", id);
await mkdir(out, { recursive: true });
const server = spawn("npx", ["serve", "-l", "4400", "public"], { stdio: "ignore" });
// Wait until the static server answers before the browser starts.
for (let attempt = 0; ; attempt++) {
  try {
    await fetch("http://localhost:4400/");
    break;
  } catch (error) {
    if (attempt === 50) throw new Error("the static server didn't start on port 4400");
    await new Promise((resolve) => setTimeout(resolve, 200));
  }
}
const browser = await chromium.launch();
const context = await browser.newContext({
  viewport: recipe.viewport,
  colorScheme: "light",
  recordVideo: { dir: out, size: recipe.viewport },
});
await context.tracing.start({ screenshots: true, snapshots: true });
const page = await context.newPage();
const errors = [];
page.on("pageerror", (error) => errors.push(String(error)));
const checkpoints = [];
await recipe.run(page, {
  baseURL: "http://localhost:4400",
  checkpoint: async (name) => {
    const file = path.join(out, name + ".png");
    await page.screenshot({ path: file });
    checkpoints.push(file);
  },
});
await context.tracing.stop({ path: path.join(out, "trace.zip") });
const raw = await page.video().path();
await context.close();
await browser.close();
server.kill();

const mp4 = path.join(out, id + ".mp4");
execFileSync("ffmpeg", ["-y", "-i", raw, "-c:v", "libx264", "-pix_fmt", "yuv420p", "-movflags", "+faststart", mp4], { stdio: "ignore" });
await rename(raw, path.join(out, "source.webm"));
const revision = execFileSync("git", ["rev-parse", "HEAD"]).toString().trim();
const dirty = execFileSync("git", ["status", "--porcelain"]).toString().trim() !== "";
const prototypeURL = PROTOTYPE_ORIGIN + recipe.route;
await writeFile(path.join(out, "manifest.json"), JSON.stringify({ recipe: id, revision, dirty, viewport: recipe.viewport, prototypeURL, checkpoints, errors, capturedAt: new Date().toISOString() }, null, 2) + "\n");
await writeFile(path.join(out, "message.md"), recipe.message(prototypeURL) + "\n");
console.log("Wrote " + out);
