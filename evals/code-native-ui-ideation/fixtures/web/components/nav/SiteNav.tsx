import Link from 'next/link';
import { siteConfig } from '../../site.config';
import styles from './SiteNav.module.css';

export function SiteNav() {
  return (
    <header className={styles.bar}>
      <Link href="/" className={styles.name}>{siteConfig.name}</Link>
      <nav aria-label="Main">
        <ul className={styles.links}>
          {siteConfig.nav.map((item) => (
            <li key={item.href}><Link href={item.href}>{item.label}</Link></li>
          ))}
        </ul>
      </nav>
    </header>
  );
}
