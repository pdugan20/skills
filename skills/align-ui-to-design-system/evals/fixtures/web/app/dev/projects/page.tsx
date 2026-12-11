import { ProjectCard } from '../../../components/ProjectCard';

export default function ProjectsDevRoute() {
  return (
    <main>
      <ProjectCard title="Tide tables" href="/projects/tide-tables" meta="2026 · Data visualization" />
      <ProjectCard title="A very long project title that wraps across several lines" href="/projects/long" meta="2025 · Editorial" />
    </main>
  );
}
