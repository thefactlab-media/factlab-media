# 3D map shots (OpenStreetMap + Blender)

Worked example: Quebec Bridge swoop (Dec 2026). Adapt per story; paths in the scripts are from that test.

1. Find the place: `https://nominatim.openstreetmap.org/search?q=<place>&format=json&limit=1` (send a User-Agent).
2. Download a SMALL area: `https://api.openstreetmap.org/api/0.6/map?bbox=<minlon>,<minlat>,<maxlon>,<maxlat>`
   (about 0.03 x 0.02 degrees; the API refuses more than 50,000 nodes, so shrink the box if it says so).
3. `prep.py` turns the OSM XML into shapes in metres (buildings, roads, water, parks, the hero structure).
4. Paint the ground as a 2D map image (water, parks, roads) with PIL and put it on a plane in Blender; only
   buildings, bridges and the hero structure are 3D (extruded footprints). Painting the ground avoids broken
   polygons from OSM multipolygons.
5. `map3d.py START END` renders with Cycles (8 samples, denoise, 50% resolution, transparent film) and writes
   the pin's screen position per frame to pin.json; render in chunks under 9 minutes.
6. `compose.py` puts a sky gradient behind, then the two-line headline, the pin label, captions, the
   "© OpenStreetMap contributors" credit (required by the ODbL licence) and the FORGELORE mark.
