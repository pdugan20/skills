import { api } from "./api";
import { bufferRows } from "./writer";

let unsubscribe: (() => void) | null = null;

export function startNotesListener(userId: string): void {
  unsubscribe = api.subscribe(`notes/${userId}`, async (snapshot) => {
    const rows = await api.fetchMetadata(snapshot.ids);
    bufferRows(rows);
  });
}

export function stopNotesListener(): void {
  unsubscribe?.();
  unsubscribe = null;
}
