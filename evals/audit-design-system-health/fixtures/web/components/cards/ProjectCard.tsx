export function ProjectCard({ title, meta }: { title: string; meta: string }) {
  return (
    <article className="grid gap-[22px] rounded-card bg-surface p-[18px]">
      <h3 className="font-display text-3xl">{title}</h3>
      <p className="text-[#3b3b3b]">{meta}</p>
    </article>
  );
}
