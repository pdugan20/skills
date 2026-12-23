export interface Contact {
  name: string;
  path: string;
  strength: number;
  palette: string;
  dry?: boolean;
}

/** Builds a score contact from its name, path, strength and palette. */
export function contact(name: string, path: string, strength: number, palette: string): Contact {
  return { name, path, strength, palette };
}
