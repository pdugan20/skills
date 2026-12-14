import type { Point, Wash } from "./geometry.ts";
import { supportArrival } from "./support.ts";

/** The LCD shows wherever the case's support has turned opaque, so the screen sits on painted ground. */
export function lcdVisible(
  pixel: Point,
  washes: Wash[],
  time: number,
): boolean {
  return supportArrival(pixel, washes, "case") <= time;
}
