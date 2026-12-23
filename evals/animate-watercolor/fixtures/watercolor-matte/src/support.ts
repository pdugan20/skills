export interface Region {
  name: string;
  start: number;
  end: number;
  cloth: boolean;
  box: [number, number, number, number];
}

/**
 * The part of a cloth region's box where opaque paper is laid under the painting, so the page doesn't show through
 * white cloth. The paper goes down over the whole box as soon as the region's contact starts.
 */
export function clothSupport(
  region: Region,
  elapsed: number,
): [number, number, number, number] | null {
  if (!region.cloth || elapsed < region.start) {
    return null;
  }
  return region.box;
}
