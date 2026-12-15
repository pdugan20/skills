import { bulkImport } from "./bulk-import.js";
import { uploadFile } from "./upload.js";

export const routes = [
  { method: "POST", path: "/files", handler: uploadFile },
  { method: "POST", path: "/files/bulk", handler: bulkImport },
];
