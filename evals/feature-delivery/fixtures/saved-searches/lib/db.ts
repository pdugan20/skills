import { mkdir, readFile, rename, writeFile } from "node:fs/promises";
import path from "node:path";

/** The app's data store: one JSON file per collection under DATA_DIR, written atomically. */
const DATA_DIR = process.env.DATA_DIR ?? path.join(process.cwd(), "data");

export async function readCollection<T>(name: string): Promise<T[]> {
  try {
    return JSON.parse(await readFile(path.join(DATA_DIR, name + ".json"), "utf8")) as T[];
  } catch (error) {
    if ((error as NodeJS.ErrnoException).code === "ENOENT") return [];
    throw error;
  }
}

export async function writeCollection<T>(name: string, items: T[]): Promise<void> {
  await mkdir(DATA_DIR, { recursive: true });
  const target = path.join(DATA_DIR, name + ".json");
  await writeFile(target + ".tmp", JSON.stringify(items, null, 2));
  await rename(target + ".tmp", target);
}

export type Listing = { id: string; title: string };

export async function searchListings(q: string): Promise<Listing[]> {
  const listings = await readCollection<Listing>("listings");
  return listings.filter((listing) => listing.title.toLowerCase().includes(q.toLowerCase()));
}
