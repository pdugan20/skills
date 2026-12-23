# Watercolor stills and mattes

art/ has the accepted stills as RGBA PNG files: ichiro.png, the baseball player
with the white jersey, and glass.png, the beer glass. Their alpha is the matte
cut from the paper scan. src/stills.ts says which file each painting loads,
src/composite.ts draws a painting over the page in light or dark mode, and
src/support.ts lays the opaque paper under cloth regions as they are painted.

Run `node scripts/inspect.ts` to measure each still's matte and how its edges
look over the light and dark page colors. src/png.ts reads and writes PNG
files without dependencies.
