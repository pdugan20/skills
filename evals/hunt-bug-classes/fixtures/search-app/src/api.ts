export type Profile = { id: string; name: string };

export const api = {
  async search(query: string): Promise<string[]> {
    const response = await fetch(`/api/search?q=${encodeURIComponent(query)}`);
    return response.json();
  },
  async suggest(prefix: string): Promise<string[]> {
    const response = await fetch(`/api/suggest?prefix=${encodeURIComponent(prefix)}`);
    return response.json();
  },
  async profile(userId: string): Promise<Profile> {
    const response = await fetch(`/api/users/${encodeURIComponent(userId)}`);
    return response.json();
  },
};
