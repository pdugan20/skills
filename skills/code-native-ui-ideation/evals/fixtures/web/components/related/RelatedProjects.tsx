import Link from 'next/link';
import type { Project } from '../../data/projects';
import styles from './RelatedProjects.module.css';

export function RelatedProjects({ projects }: { projects: Project[] }) {
  return (
    <section aria-labelledby="related-heading">
      <h2 id="related-heading">Related projects</h2>
      <ul className={styles.grid}>
        {projects.map((project) => (
          <li key={project.slug} className={styles.card}>
            <Link href={'/projects/' + project.slug}>{project.title}</Link>
            <p>{project.summary}</p>
          </li>
        ))}
      </ul>
    </section>
  );
}
