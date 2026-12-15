import { api } from "./api";
import { bufferRows } from "./writer";

let unsubscribe: (() => void) | null = null;

export function startFeedListener(userId: string): void {
  unsubscribe = api.subscribe(`feeds/${userId}`, async (snapshot) => {
    const rows = await api.fetchMetadata(snapshot.ids);
    bufferRows(rows);
  });
}

export function stopFeedListener(): void {
  unsubscribe?.();
  unsubscribe = null;
}
