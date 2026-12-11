# Watercolor ink and graphite

src/sampler.ts turns an SVG path into points and draws a contact's line through
them. src/scoreHelper.ts builds score contacts, and src/brush.ts deposits each
contact's pigment. scores/device.ts is the new music device; scores/ichiro.ts is
the accepted painting whose early structure the device should match.

Run `node scripts/segments.ts` to print the line segments the sampler draws for
the device's ink entry.
