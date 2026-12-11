import { SUPPORT } from "./config.ts";
import { distanceToSegment, type Point, type Wash } from "./geometry.ts";

/**
 * When a region pixel turns opaque: the start time of the nearest of the region's first washes, at any distance up
 * to SUPPORT.maxDistance. Returns Infinity for a pixel no wash claims.
 */
export function supportArrival(
  pixel: Point,
  washes: Wash[],
  region: string,
): number {
  const own = washes.filter((wash) => wash.region === region);
  const first = Math.min(...own.map((wash) => wash.start));
  let nearest: Wash | undefined;
  let nearestDistance = Number.POSITIVE_INFINITY;
  for (const wash of own.filter((candidate) => candidate.start === first)) {
    const distance = distanceToSegment(pixel, wash.from, wash.to);
    if (distance < nearestDistance) {
      nearest = wash;
      nearestDistance = distance;
    }
  }
  return nearest && nearestDistance <= SUPPORT.maxDistance
    ? nearest.start
    : Number.POSITIVE_INFINITY;
}
