export function TalkCard({ title, venue }: { title: string; venue: string }) {
  return (
    <article className="grid gap-3 rounded-card border border-border p-4">
      <h3 className="text-xl text-text">{title}</h3>
      <p className="text-muted">{venue}</p>
    </article>
  );
}
