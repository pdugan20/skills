import { requireUser } from "../auth.js";
import { MAX_UPLOAD_BYTES, saveFile } from "../storage.js";

export async function uploadFile(req, res) {
  const user = await requireUser(req);
  if (!user.permissions.includes("files:write")) {
    return res.status(403).json({ error: "forbidden" });
  }
  if (req.body.length > MAX_UPLOAD_BYTES) {
    return res.status(413).json({ error: "too large" });
  }
  const id = await saveFile(user.orgId, req.headers["x-filename"], req.body);
  return res.status(201).json({ id });
}
