import { type Region, clothSupport } from "./support.ts";

export const PAGE = {
  light: "rgb(250, 246, 238)",
  dark: "rgb(24, 24, 28)",
} as const;
const PAPER = "rgb(250, 246, 238)";

/** Draws one frame of a painting: page, cloth support, then each region's reveal of the still, left to right. */
export function drawFrame(
  context: CanvasRenderingContext2D,
  still: CanvasImageSource,
  regions: Region[],
  elapsed: number,
  theme: keyof typeof PAGE,
): void {
  context.fillStyle = PAGE[theme];
  context.fillRect(0, 0, 240, 320);
  for (const region of regions) {
    const support = clothSupport(region, elapsed);
    if (support) {
      context.fillStyle = PAPER;
      context.fillRect(...support);
    }
  }
  for (const region of regions) {
    const t = Math.min(
      1,
      Math.max(0, (elapsed - region.start) / (region.end - region.start)),
    );
    const [x, y, width, height] = region.box;
    if (t > 0) {
      context.drawImage(
        still,
        x,
        y,
        width * t,
        height,
        x,
        y,
        width * t,
        height,
      );
    }
  }
}
