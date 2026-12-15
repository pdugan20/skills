import { canOpen } from "./access";
import { api } from "./api";

export const view = { threadId: null as string | null, messages: [] as string[] };

export async function openThread(threadId: string, role: string): Promise<void> {
  if (!canOpen(role)) {
    return;
  }
  view.threadId = threadId;
  const messages = await api.messages(threadId);
  view.messages = messages;
}
