import { backgroundStore } from "./store";

let flushTimer: ReturnType<typeof setTimeout> | null = null;

export function bufferRows(rows: Record<string, unknown>[]): void {
  backgroundStore.stage("rows", rows);
  flushTimer ??= setTimeout(flush, 150);
}

function flush(): void {
  flushTimer = null;
  backgroundStore.commit();
}
