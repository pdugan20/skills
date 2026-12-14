import { paintings, type PaintingName } from "../registry";
import { Rail } from "./Rail";

export interface Region {
  name: string;
  start: number;
  end: number;
  brush: string;
  box: [number, number, number, number];
}

/** Plays one painting's score: each region's brush contact reveals its part of the accepted still. */
export class WatercolorPlayer {
  private frame = 0;
  private startedAt = 0;
  private readonly still = new Image();

  constructor(
    private readonly canvas: HTMLCanvasElement,
    private readonly name: PaintingName,
  ) {
    this.still.src = `art/${name}.png`;
  }

  play(): void {
    cancelAnimationFrame(this.frame);
    this.startedAt = performance.now();
    this.frame = requestAnimationFrame(this.tick);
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
    if (elapsed < score.duration) {
      this.frame = requestAnimationFrame(this.tick);
    }
  };
}
