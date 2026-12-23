export interface Point {
  x: number;
  y: number;
}

export interface Wash {
  name: string;
  region: string;
  start: number;
  end: number;
  from: Point;
  to: Point;
  radius: number;
}

/** Distance from a point to the segment between two points. */
export function distanceToSegment(
  point: Point,
  from: Point,
  to: Point,
): number {
  const dx = to.x - from.x;
  const dy = to.y - from.y;
  const length = dx * dx + dy * dy;
  const t =
    length === 0
      ? 0
      : Math.min(
          1,
          Math.max(
            0,
            ((point.x - from.x) * dx + (point.y - from.y) * dy) / length,
          ),
        );
  return Math.hypot(point.x - (from.x + t * dx), point.y - (from.y + t * dy));
}
