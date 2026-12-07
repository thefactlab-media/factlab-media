"""Hoover Dam map: OSM extract -> shapes in metres (adapted from tools/map/prep.py). Usage: python3 map_prep.py in.osm out_dir"""
import xml.etree.ElementTree as ET, json, math, sys
from shapely.geometry import LineString, Polygon, box, mapping
from shapely.ops import polygonize, unary_union
src, out_dir = sys.argv[1], sys.argv[2]
r = ET.parse(src).getroot()
b = r.find('bounds'); minlat, minlon, maxlat, maxlon = (float(b.get(k)) for k in ('minlat', 'minlon', 'maxlat', 'maxlon'))
lat0, lon0 = (minlat + maxlat) / 2, (minlon + maxlon) / 2
kx, ky = math.cos(math.radians(lat0)) * 111320, 110540
def xy(lat, lon): return ((lon - lon0) * kx, (lat - lat0) * ky)
nodes = {n.get('id'): xy(float(n.get('lat')), float(n.get('lon'))) for n in r.iter('node')}
ways = {}
for w in r.iter('way'):
    pts = [nodes[nd.get('ref')] for nd in w.iter('nd') if nd.get('ref') in nodes]
    ways[w.get('id')] = (pts, {t.get('k'): t.get('v') for t in w.iter('tag')})
frame = box(*xy(minlat, minlon), *xy(maxlat, maxlon))
out = {"buildings": [], "roads": [], "water": [], "dam": [], "center": [lat0, lon0]}
WIDTH = {'motorway': 16, 'trunk': 12, 'primary': 10, 'secondary': 8, 'tertiary': 7, 'motorway_link': 7, 'unclassified': 7, 'service': 5}
for wid, (pts, t) in ways.items():
    if len(pts) < 2: continue
    if 'building' in t and len(pts) > 3:
        out["buildings"].append({"pts": pts[:-1], "h": 6 + (int(wid) % 4) * 2})
    elif t.get('highway') in WIDTH:
        out["roads"].append({"pts": pts, "w": WIDTH[t['highway']], "bridge": t.get('bridge') in ('yes', 'viaduct')})
    if t.get('name') == 'Hoover Dam' and t.get('waterway') == 'dam':
        out["dam"].append({"pts": pts[:-1] if pts[0] == pts[-1] else pts})
lines = [frame.exterior]
for rel in r.iter('relation'):
    t = {x.get('k'): x.get('v') for x in rel.iter('tag')}
    if t.get('natural') == 'water' and t.get('water') == 'reservoir':
        for m in rel.iter('member'):
            if m.get('type') == 'way' and m.get('ref') in ways and len(ways[m.get('ref')][0]) > 1:
                lines.append(LineString(ways[m.get('ref')][0]))
dam = Polygon(out["dam"][0]["pts"])
pieces = []
for poly in polygonize(unary_union([l.intersection(frame) if not l.equals(frame.exterior) else l for l in lines])):
    if poly.area < 5000: continue
    pieces.append(poly)
# water = pieces that touch the river/lake: classify by a point test against OSM river lines and lake names is hard; keep
# pieces whose representative point lies inside a reservoir ring built from closed member chains
out["pieces"] = [list(p.exterior.coords)[:-1] for p in pieces]
out["frame"] = list(frame.bounds)
json.dump(out, open(f'{out_dir}/scene.json', 'w'))
from PIL import Image, ImageDraw
x0, y0, x1, y1 = frame.bounds; S = 1000 / (x1 - x0)
im = Image.new('RGB', (1000, int((y1 - y0) * S)), 'white'); d = ImageDraw.Draw(im)
P = lambda p: ((p[0] - x0) * S, (y1 - p[1]) * S)
for i, p in enumerate(pieces):
    d.polygon([P(q) for q in p.exterior.coords], fill=((i * 70) % 255, 120, (i * 130) % 255), outline='black')
    c = p.representative_point(); d.text(P((c.x, c.y)), str(i), fill='black')
d.polygon([P(q) for q in dam.exterior.coords], fill='orange')
for rd in out['roads']: d.line([P(q) for q in rd['pts']], fill='black', width=2)
im.save(f'{out_dir}/pieces.png'); print(len(pieces), 'pieces', [round(p.area) for p in pieces])
