export interface Point {
  x: number;
  y: number;
}

/** Samples an SVG path of M and L commands into points, every few units along each segment. */
export function samplePath(d: string, spacing = 5): Point[] {
  const points: Point[] = [];
  let current: Point = { x: 0, y: 0 };
  for (const [, command, x, y] of d.matchAll(/([ML])\s*(-?[\d.]+)\s+(-?[\d.]+)/g)) {
    const next = { x: Number(x), y: Number(y) };
    if (command === "L") {
      const steps = Math.max(1, Math.ceil(Math.hypot(next.x - current.x, next.y - current.y) / spacing));
      for (let step = 1; step < steps; step++) {
        const t = step / steps;
        points.push({ x: current.x + (next.x - current.x) * t, y: current.y + (next.y - current.y) * t });
      }
    }
    points.push(next);
    current = next;
  }
  return points;
}

/** Draws a contact's line through its samples. */
export function drawSamples(context: CanvasRenderingContext2D, samples: Point[]): void {
  context.beginPath();
  context.moveTo(samples[0].x, samples[0].y);
  for (const point of samples.slice(1)) {
    context.lineTo(point.x, point.y);
  }
  context.stroke();
}
