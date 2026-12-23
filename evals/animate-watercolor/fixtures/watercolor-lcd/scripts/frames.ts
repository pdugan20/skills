import score from "../scores/music-player.json" with { type: "json" };
import type { Wash } from "../src/geometry.ts";
import { lcdVisible } from "../src/lcdMask.ts";
import { pigmentReached } from "../src/pigment.ts";

// For each early frame, the share of LCD pixels the mask shows and the share pigment has actually reached.
const washes = score.washes as Wash[];
const { x, y, width, height } = score.regions.lcd;
const pixels = [];
for (let px = x; px < x + width; px += 2) {
  for (let py = y; py < y + height; py += 2) {
    pixels.push({ x: px, y: py });
  }
}
for (let frame = 0; frame <= 8; frame++) {
  const time = frame / 10;
  const shown =
    pixels.filter((pixel) => lcdVisible(pixel, washes, time)).length /
    pixels.length;
  const painted =
    pixels.filter((pixel) => pigmentReached(pixel, washes, time)).length /
    pixels.length;
  console.log(
    `t = ${time.toFixed(1)} s: LCD shown ${(shown * 100).toFixed(0)}%, pigment under it ${(painted * 100).toFixed(0)}%`,
  );
}
