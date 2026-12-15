import { openStore } from "@acme/local-store";

export const mainStore = openStore("app.db");
export const backgroundStore = openStore("app.db", { connection: "background" });
