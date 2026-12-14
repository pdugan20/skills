import { useSyncExternalStore } from 'react';
import { messageStore } from './messageStore';

export function useThreadMessages(threadId: string) {
  return useSyncExternalStore(messageStore.subscribe, () => messageStore.messagesFor(threadId));
}
