export function Button({ children }: { children: React.ReactNode }) {
  return <button style={{ background: 'var(--color-accent)', padding: 'var(--space-2) var(--space-4)' }}>{children}</button>;
}
