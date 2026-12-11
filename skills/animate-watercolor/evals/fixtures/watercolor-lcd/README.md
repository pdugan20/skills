# Watercolor music player

scores/music-player.json is the new music player painting. Its case is painted
by washes, and its LCD is an emissive screen that glows in dark mode.

- src/support.ts builds opaque support: the paper under a region turns opaque
  where a wash will land, so the painting doesn't show the page through gaps.
- src/pigment.ts gives the pigment footprint a wash has actually laid down by
  a given time.
- src/lcdMask.ts decides which LCD pixels show at a given time.
- src/config.ts holds the support settings every painting shares.
- scores/accepted/ has the two accepted reference paintings' scores.

Run `node scripts/frames.ts` to print, for each early frame, how much of the
LCD shows and how much pigment has reached it.
