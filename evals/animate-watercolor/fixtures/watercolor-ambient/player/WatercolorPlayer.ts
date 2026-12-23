import { Carbonation } from "../ambient/carbonation.ts";
import { Droplet } from "../ambient/droplet.ts";
import { paintings, type PaintingName } from "../registry.ts";
import { Rail, type Region } from "./Rail.ts";

// Keep drawing briefly after the last brush contact so the ambient motion gets going.
const SETTLE_SECONDS = 1;

/** Plays one painting's score, then its ambient motion: bubbles in the glass and a droplet down its side. */
export class WatercolorPlayer {
  private frame = 0;
  private startedAt = 0;
  private readonly canvas: HTMLCanvasElement;
  private readonly name: PaintingName;
  private readonly still = new Image();

  constructor(canvas: HTMLCanvasElement, name: PaintingName) {
    this.canvas = canvas;
    this.name = name;
    this.still.src = `art/${name}.png`;
  }

  /** Starts the painting; the Replay button calls this again. */
  play(): void {
    if (this.startedAt === 0) {
      this.startedAt = performance.now();
    }
    this.frame = requestAnimationFrame(this.tick);
  }

  /** Called when the page is hidden. */
  stop(): void {
    cancelAnimationFrame(this.frame);
  }

  private readonly tick = (now: number): void => {
    const score = paintings[this.name];
    const elapsed = (now - this.startedAt) / 1000;
    const context = this.canvas.getContext("2d");
    if (!context || !this.still.complete) {
      this.frame = requestAnimationFrame(this.tick);
      return;
    }
    context.clearRect(0, 0, this.canvas.width, this.canvas.height);
    for (const region of score.regions as Region[]) {
      Rail.paint(context, this.still, region, Rail.progress(region, elapsed));
    }
    const ambientElapsed = elapsed - score.duration;
    if (ambientElapsed > 0) {
      Carbonation.draw(
        context,
        score.ambient.bubbles.box as [number, number, number, number],
        ambientElapsed,
      );
      Droplet.draw(context, score.ambient.droplet, ambientElapsed);
    }
    if (elapsed < score.duration + SETTLE_SECONDS) {
      this.frame = requestAnimationFrame(this.tick);
    }
  };
}
