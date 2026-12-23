import styles from './ProjectCard.module.css';

export function ProjectCard({ title, href, meta }: { title: string; href: string; meta: string }) {
  return (
    <article className={styles.card}>
      <a className={styles.link} href={href}>
        <h3 className={styles.title}>{title}</h3>
      </a>
      <p className={styles.meta}>{meta}</p>
    </article>
  );
}
