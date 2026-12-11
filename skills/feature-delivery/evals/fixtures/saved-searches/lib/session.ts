import { cookies } from "next/headers";

export type User = { id: string; email: string };

/** The signed-in user from the session cookie, or null. Sessions are issued by the existing sign-in flow. */
export async function getCurrentUser(): Promise<User | null> {
  const value = (await cookies()).get("session")?.value;
  if (!value) return null;
  const [id, email] = Buffer.from(value, "base64url").toString().split(":");
  return id && email ? { id, email } : null;
}
