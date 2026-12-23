# Design system

- Tokens live in app/globals.css as CSS custom properties. tailwind.config.ts aliases them so utilities like bg-surface and p-4 resolve to tokens.
- components/ui holds the shadcn primitives. Their variants map onto the tokens through cva.
- Charts use their own palette in components/charts/palette.ts. Don't replace it with UI tokens.
- app/not-found.tsx uses a high-contrast fallback that must render even if the stylesheet fails.
- Anything under app/experiments is exempt until it graduates.
- scripts/ui-guard.mjs runs in CI and blocks raw hex colors in component style objects.
