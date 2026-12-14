import ichiro from "./scores/ichiro.json";

export const paintings = { ichiro } as const;
export type PaintingName = keyof typeof paintings;
