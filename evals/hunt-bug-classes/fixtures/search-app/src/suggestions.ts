import { api } from "./api";

let latestRequest = 0;
export let suggestions: string[] = [];

export async function loadSuggestions(prefix: string): Promise<void> {
  const request = ++latestRequest;
  const next = await api.suggest(prefix);
  if (request !== latestRequest) {
    return;
  }
  suggestions = next;
}
