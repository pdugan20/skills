import { tokens } from '../theme/tokens';

export function Card({ children }: { children: React.ReactNode }) {
  return <section style={{ padding: tokens.space.l, borderRadius: tokens.radius.card, background: tokens.color.surface }}>{children}</section>;
}
