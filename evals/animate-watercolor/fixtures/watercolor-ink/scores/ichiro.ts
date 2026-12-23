import type { Contact } from "../src/scoreHelper.ts";

/** The accepted painting. Its early structure is light, separate contacts with lifts, and its graphite is dry. */
export const ichiro: Contact[] = [
  { name: "cap edge", path: "M20 4 L44 4", strength: 0.45, palette: "sepia" },
  { name: "shoulder edge", path: "M70 30 L92 30", strength: 0.4, palette: "sepia" },
  { name: "jersey wash", path: "M10 20 L100 20 L100 90 L10 90", strength: 0.6, palette: "cool-white" },
  { name: "bat return", path: "M80 6 L96 60", strength: 0.3, palette: "graphite", dry: true },
  { name: "sleeve return", path: "M14 40 L30 52", strength: 0.3, palette: "graphite", dry: true },
];
