const sessions = new Map();

export function startSession(token, user) {
  sessions.set(token, { user });
}

export async function requireUser(req) {
  const session = sessions.get(req.headers.authorization);
  if (!session) {
    const error = new Error("unauthorized");
    error.status = 401;
    throw error;
  }
  return session.user;
}
