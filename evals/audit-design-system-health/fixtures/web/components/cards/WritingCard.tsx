export function WritingCard({ title, date }: { title: string; date: string }) {
  return (
    <article className="grid gap-3 rounded-card border border-[#e5e5e5] p-[16px]">
      <h3 className="text-xl text-text">{title}</h3>
      <time className="text-muted">{date}</time>
    </article>
  );
}
