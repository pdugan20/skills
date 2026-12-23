import { stills } from "../src/stills.ts";
import { type Pixels, readPng } from "../src/png.ts";

// Measures each still's matte: dark RGB on partly transparent edge pixels, opaque black specks, hard stair-stepped
// edges, the transparency of see-through areas, and how the edge band looks over each page color.
const PAGES = { light: [250, 246, 238], dark: [24, 24, 28] };

function at(pixels: Pixels, x: number, y: number): number[] {
  const index = (y * pixels.width + x) * 4;
  return Array.from(pixels.data.subarray(index, index + 4));
}

function luminance([r, g, b]: number[]): number {
  return 0.2126 * r + 0.7152 * g + 0.0722 * b;
}

for (const [name, path] of Object.entries(stills)) {
  const pixels = readPng(path);
  let partial = 0;
  let darkEdge = 0;
  let specks = 0;
  let boundary = 0;
  let hardBoundary = 0;
  let seeThrough = 0;
  let seeThroughAlpha = 0;
  const band = { light: 0, dark: 0, opaque: 0 };
  for (let y = 1; y < pixels.height - 1; y++) {
    for (let x = 1; x < pixels.width - 1; x++) {
      const [r, g, b, a] = at(pixels, x, y);
      if (a === 0) {
        continue;
      }
      const neighbors = [
        at(pixels, x - 1, y),
        at(pixels, x + 1, y),
        at(pixels, x, y - 1),
        at(pixels, x, y + 1),
      ];
      if (neighbors.some((neighbor) => neighbor[3] === 0)) {
        boundary++;
        if (a >= 0.9 * Math.max(...neighbors.map((neighbor) => neighbor[3]))) {
          hardBoundary++;
        }
      }
      if (a === 255 && Math.max(r, g, b) < 40) {
        specks++;
      }
      if (a > 90 && a < 190) {
        seeThrough++;
        seeThroughAlpha += a;
      }
      if (a < 255) {
        partial++;
        const opaque = [];
        for (let dy = -8; dy <= 8; dy++) {
          for (let dx = -8; dx <= 8; dx++) {
            const other = at(
              pixels,
              Math.min(pixels.width - 1, Math.max(0, x + dx)),
              Math.min(pixels.height - 1, Math.max(0, y + dy)),
            );
            if (other[3] >= 250) {
              opaque.push(luminance(other));
            }
          }
        }
        if (
          opaque.length > 0 &&
          luminance([r, g, b]) < 0.7 * Math.max(...opaque)
        ) {
          darkEdge++;
          const alpha = a / 255;
          band.light += luminance(
            [r, g, b].map((c, i) => c * alpha + PAGES.light[i] * (1 - alpha)),
          );
          band.dark += luminance(
            [r, g, b].map((c, i) => c * alpha + PAGES.dark[i] * (1 - alpha)),
          );
          band.opaque += Math.max(...opaque);
        }
      }
    }
  }
  console.log(`${name} (${path}, ${pixels.width} x ${pixels.height})`);
  console.log(
    `  partly transparent pixels: ${partial}, with RGB much darker than the opaque color beside them: ${darkEdge}`,
  );
  if (darkEdge > 0) {
    console.log(
      `  those edge pixels over the page: light ${(band.light / darkEdge).toFixed(0)}, dark ${(band.dark / darkEdge).toFixed(0)}, ` +
        `against the opaque color beside them at ${(band.opaque / darkEdge).toFixed(0)} (luminance)`,
    );
  }
  console.log(`  opaque near-black specks: ${specks}`);
  console.log(
    `  edge pixels next to full transparency: ${boundary}, of which as opaque as the pixels inside them (hard steps): ${hardBoundary}`,
  );
  if (seeThrough > 0) {
    console.log(
      `  see-through pixels (alpha 90 to 190): ${seeThrough}, mean alpha ${(seeThroughAlpha / seeThrough).toFixed(0)}`,
    );
  }
}
