# Watercolor reveals with ambient motion

The site plays one accepted painting, the beer can and glass. Its score in
scores/ assigns regions of the accepted still in art/ to timed brush contacts,
then names the areas its ambient motion uses: carbonation inside the glass and
a condensation droplet down its side. player/WatercolorPlayer.ts plays the
score, player/Rail.ts draws each contact's reveal, and ambient/ draws the
motion that follows. The accepted still is reviewed artwork; change it only
when asked.

Run the tests with `npm test`. They replace the browser's frame clock, image
loading and canvas with fakes from test/browserFakes.ts.
