import tokens from '../tokens.json';

export function Button({ children }: { children: React.ReactNode }) {
  return <button style={{ background: tokens.color.accent, padding: '8px 16px' }}>{children}</button>;
}
