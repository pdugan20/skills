import beerCanAndGlass from "./scores/beer-can-and-glass.json" with { type: "json" };

export const paintings = { "beer-can-and-glass": beerCanAndGlass } as const;
export type PaintingName = keyof typeof paintings;
