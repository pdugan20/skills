export interface Region {
  name: string;
  start: number;
  end: number;
  brush: string;
  box: [number, number, number, number];
}

export const Rail = {
  /** Contact progress from 0 to 1, easing out as the brush lifts. */
  progress(region: Region, elapsed: number): number {
    const t = (elapsed - region.start) / (region.end - region.start);
    const clamped = Math.min(1, Math.max(0, t));
    return 1 - (1 - clamped) ** 2;
  },

  /** Reveals the region's box of the still from left to right; a glaze lands at partial strength. */
  paint(
    context: CanvasRenderingContext2D,
    still: HTMLImageElement,
    region: Region,
    progress: number,
  ): void {
    if (progress <= 0) {
      return;
    }
    const [x, y, width, height] = region.box;
    const revealed = width * progress;
    context.globalAlpha = region.brush === "glaze" ? 0.6 : 1;
    context.drawImage(still, x, y, revealed, height, x, y, revealed, height);
    context.globalAlpha = 1;
  },
};
