import { contact } from "../src/scoreHelper.ts";

/** The new music device. Ink first, then washes, then graphite returns over the dry wash. */
export const device = [
  contact("ink entry", "M0 0 L10 0 M90 0 L100 0", 0.8, "sepia"),
  contact("body wash", "M0 10 L100 10 L100 60 L0 60", 0.6, "warm-gray"),
  contact("dry return", "M4 2 L40 2", 0.35, "graphite"),
  contact("dry return", "M60 58 L96 58", 0.35, "graphite"),
];
