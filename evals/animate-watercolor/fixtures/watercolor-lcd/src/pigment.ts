import { distanceToSegment, type Point, type Wash } from "./geometry.ts";

/** Whether any wash has laid pigment on this pixel by the given time: the brush travels from `from` to `to`. */
export function pigmentReached(
  pixel: Point,
  washes: Wash[],
  time: number,
): boolean {
  return washes.some((wash) => {
    if (time < wash.start) {
      return false;
    }
    const progress = Math.min(1, (time - wash.start) / (wash.end - wash.start));
    const tip = {
      x: wash.from.x + (wash.to.x - wash.from.x) * progress,
      y: wash.from.y + (wash.to.y - wash.from.y) * progress,
    };
    return distanceToSegment(pixel, wash.from, tip) <= wash.radius;
  });
}
