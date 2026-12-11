import { projects } from '../../../data/projects';
import { RelatedProjects } from '../../../components/related/RelatedProjects';

export default function TideTablesPage() {
  const project = projects[0];
  const related = projects.filter((item) => item.slug !== project.slug).slice(0, 3);
  return (
    <main>
      <h1>{project.title}</h1>
      <p>{project.summary}</p>
      <RelatedProjects projects={related} />
    </main>
  );
}
