import { api } from "./api";

type SearchState = {
  query: string;
  results: string[];
  loading: boolean;
};

export const state: SearchState = { query: "", results: [], loading: false };

export async function onQueryChange(query: string): Promise<void> {
  state.query = query;
  state.loading = true;
  const results = await api.search(query);
  state.results = results;
  state.loading = false;
}
