export type Snapshot = { ids: string[] };

export const api = {
  subscribe(path: string, onSnapshot: (snapshot: Snapshot) => void): () => void {
    const source = new EventSource(`/stream/${path}`);
    source.onmessage = (event) => onSnapshot(JSON.parse(event.data));
    return () => source.close();
  },
  async fetchMetadata(ids: string[]): Promise<Record<string, unknown>[]> {
    const response = await fetch(`/api/metadata?ids=${ids.join(",")}`);
    return response.json();
  },
};
