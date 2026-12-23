import focus from '../styles/focus.module.css';
import styles from './ArticleCard.module.css';

export function ArticleCard({ title, href, meta }: { title: string; href: string; meta: string }) {
  return (
    <article className={styles.card}>
      <a className={focus.focusRing} href={href}>
        <h3>{title}</h3>
      </a>
      <p className={styles.meta}>{meta}</p>
    </article>
  );
}
