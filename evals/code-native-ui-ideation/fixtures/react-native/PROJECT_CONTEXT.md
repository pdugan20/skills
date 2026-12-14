# React Native project context

This is an existing messenger application. The workspace holds its source. Dependencies aren't installed.

- The app has an on-device Storybook, started from index.js only when STORYBOOK_ENABLED is set, and excluded from production bundles.
- src/storybook/FixtureProviders.tsx wraps stories in resettable navigation, state, theme and data providers.
- src/fixtures/conversations.ts covers short and long messages, incoming and outgoing messages, existing reactions and multiple reaction counts.
- Design tokens and message primitives are shared with the production app.
- Storybook controls can switch component props without changing fixture data.
- The comparison must be exercised in the native simulator or development client.
