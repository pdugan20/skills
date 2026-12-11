export type Workspace = { id: string; ownerId: string; name: string };

/** Every read checks ownership: a caller sees only workspaces they own. */
export function canRead(workspace: Workspace, userId: string): boolean {
  return workspace.ownerId === userId;
}
