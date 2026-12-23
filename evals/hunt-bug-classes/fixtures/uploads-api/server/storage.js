import { randomUUID } from "node:crypto";
import { writeFile } from "node:fs/promises";
import path from "node:path";

export const MAX_UPLOAD_BYTES = 10 * 1024 * 1024;
const ROOT = "/var/uploads";

export async function saveFile(orgId, filename, bytes) {
  const id = randomUUID();
  const safeName = path.basename(filename);
  await writeFile(path.join(ROOT, orgId, `${id}-${safeName}`), bytes);
  return id;
}
