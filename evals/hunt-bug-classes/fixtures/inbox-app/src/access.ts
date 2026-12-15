const ROLE_CAN_OPEN: Record<string, boolean> = {
  member: true,
  guest: false,
};

export function canOpen(role: string): boolean {
  return ROLE_CAN_OPEN[role] ?? true;
}
