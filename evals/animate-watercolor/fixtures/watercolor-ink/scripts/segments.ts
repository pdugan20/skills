import { samplePath } from "../src/sampler.ts";
import { device } from "../scores/device.ts";

// Prints each straight segment drawSamples would draw for the device's ink entry.
const entry = device[0];
const samples = samplePath(entry.path);
for (let index = 1; index < samples.length; index++) {
  const from = samples[index - 1];
  const to = samples[index];
  const length = Math.hypot(to.x - from.x, to.y - from.y);
  console.log(`(${from.x}, ${from.y}) -> (${to.x}, ${to.y})  length ${length.toFixed(1)}`);
}
