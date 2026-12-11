export function Card({ children }: { children: React.ReactNode }) {
  return <section style={{ border: '1px solid #e5e5e5', padding: 18, borderRadius: 10 }}>{children}</section>;
}
