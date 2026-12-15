import { stopFeedListener } from "./feedListener";
import { stopNotesListener } from "./notesListener";
import { mainStore } from "./store";

export async function signOut(): Promise<void> {
  stopFeedListener();
  stopNotesListener();
  await new Promise((resolve) => setTimeout(resolve, 100));
  await mainStore.deleteAll("rows");
}
