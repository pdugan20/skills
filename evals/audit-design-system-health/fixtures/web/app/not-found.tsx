/** High-contrast fallback. Inline styles so it renders even if the stylesheet fails. */
export default function NotFound() {
  return (
    <main style={{ background: '#000000', color: '#ffffff', padding: 32 }}>
      <h1>Page not found</h1>
      <a href="/" style={{ color: '#ffff00' }}>Go home</a>
    </main>
  );
}
