# Watercolor reveals

Each accepted painting has a score in scores/ that assigns its regions to timed
brush contacts, and an accepted still in art/. registry.ts lists the paintings
the site can play. player/WatercolorPlayer.ts is the one controller every
painting uses, and player/Rail.ts draws each brush contact's reveal along the
shared rail. Accepted scores and stills are reviewed artwork; change them only
when asked.
