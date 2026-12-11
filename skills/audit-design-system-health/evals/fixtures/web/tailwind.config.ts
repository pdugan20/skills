import type { Config } from 'tailwindcss';

export default {
  content: ['./app/**/*.{ts,tsx,mdx}', './components/**/*.{ts,tsx}'],
  theme: {
    extend: {
      colors: {
        text: 'var(--color-text)',
        muted: 'var(--color-text-muted)',
        surface: 'var(--color-surface)',
        border: 'var(--color-border)',
        accent: 'var(--color-accent)',
      },
      borderRadius: { card: 'var(--radius-card)' },
    },
  },
} satisfies Config;
