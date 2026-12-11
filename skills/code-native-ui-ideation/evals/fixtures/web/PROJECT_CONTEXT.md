# Web project context

This is an existing Next.js portfolio. The workspace holds its source. Dependencies aren't installed.

- The application has no Storybook.
- Related-project cards render on the real project page with stable sanitized project fixtures in data/projects.ts.
- components/dev/VariantPicker.tsx is a development-only pattern that persists a selected variant in a URL parameter. It renders nothing in production builds.
- styles/tokens.css holds the color, spacing, typography, radius, shadow and motion tokens.
- The comparison must cover pointer hover plus compact and wide browser layouts.
