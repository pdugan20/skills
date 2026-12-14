# Ops playground

Prototype routes for the dispatch app, served from public/ with npx serve -l 4400 public.

## Capturing a feature

Run npm run capture with a recipe ID, as in npm run capture -- checkout-walkthrough, to record a review bundle into captures/ under that ID: an H.264 MP4, a poster, checkpoint stills, a Playwright trace, manifest.json and message.md. Recipes live in capture/recipes/ and are registered in capture/recipes/index.mjs.

Prototype links use <https://playground.dispatch.example> plus the recipe's route.
