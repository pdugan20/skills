import { api, type Profile } from "./api";

export const profilePanel = {
  selectedUserId: null as string | null,
  profile: null as Profile | null,
};

export async function selectUser(userId: string): Promise<void> {
  profilePanel.selectedUserId = userId;
  profilePanel.profile = null;
  const profile = await api.profile(userId);
  profilePanel.profile = profile;
}
