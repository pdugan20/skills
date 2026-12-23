export const api = {
  async messages(threadId: string): Promise<string[]> {
    const response = await fetch(`/api/threads/${encodeURIComponent(threadId)}/messages`);
    return response.json();
  },
};
