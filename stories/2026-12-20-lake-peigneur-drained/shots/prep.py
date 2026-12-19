"""Citicorp map: OSM extract -> shapes in metres + a painted ground image. Usage: python3 map_prep.py in.osm out_dir
Water pieces = polygonized river-area outlines that a river centre line runs through. Bridges built after 1967 are left out."""
import xml.etree.ElementTree as ET, json, math, sys
from shapely.geometry import LineString, Polygon, box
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
out = {"buildings": [], "roads": [], "rail": [], "green": [], "center": [lat0, lon0], "runways": [], "taxi": []}
WIDTH = {'motorway': 14, 'trunk': 12, 'primary': 11, 'secondary': 9, 'tertiary': 8, 'residential': 6, 'unclassified': 6,
         'service': 4, 'primary_link': 6, 'trunk_link': 6, 'secondary_link': 6}
centres = []
for wid, (pts, t) in ways.items():
    if len(pts) < 2: continue
    if t.get('aeroway') == 'runway': out['runways'].append({'pts': pts, 'ref': t.get('ref')}); continue
    if t.get('aeroway') == 'taxiway': out['taxi'].append({'pts': pts}); continue
    if 'building' in t and len(pts) > 3:
        out["buildings"].append({"pts": pts[:-1], "h": 22 + (int(wid) % 7) * 9, "id": wid})
    elif t.get('highway') in WIDTH and t.get('bridge') not in ('yes', 'viaduct', 'cantilever'):
        out["roads"].append({"pts": pts, "w": WIDTH[t['highway']]})
    elif t.get('railway') == 'rail' and t.get('bridge') != 'yes':
        out["rail"].append({"pts": pts})
    elif (t.get('natural') == 'wood' or t.get('landuse') in ('grass', 'forest', 'meadow', 'farmland') or t.get('leisure') == 'park') and len(pts) > 3 and pts[0] == pts[-1]:
        g = Polygon(pts).buffer(0).intersection(frame)
        for gg in (getattr(g, 'geoms', None) or [g]):
            if gg.geom_type == 'Polygon' and gg.area > 50: out["green"].append(list(gg.exterior.coords)[:-1])
    if t.get('waterway') == 'river': centres.append(LineString(pts))
lines = [frame.exterior]
lakeouts = []
for rel in r.iter('relation'):
    t = {x.get('k'): x.get('v') for x in rel.iter('tag')}
    if t.get('natural') == 'water' or t.get('waterway') == 'riverbank':
        for m in rel.iter('member'):
            if m.get('type') == 'way' and m.get('ref') in ways and len(ways[m.get('ref')][0]) > 1:
                lines.append(LineString(ways[m.get('ref')][0]))
                if m.get('role')=='outer': lakeouts.append(LineString(ways[m.get('ref')][0]))
for wid, (pts, t) in ways.items():
    if t.get('natural') == 'water' and len(pts) > 3: lines.append(LineString(pts))
cl = unary_union(centres)
water = []
for poly in polygonize(unary_union([l.intersection(frame) if not l.equals(frame.exterior) else l for l in lines])):
    if poly.area < 5000: continue
    if any(poly.representative_point().within(Polygon(l.coords)) for l in lakeouts if len(l.coords)>3): water.append(poly)
out["water"] = [list(p.exterior.coords)[:-1] for p in water]
out["frame"] = list(frame.bounds)
json.dump(out, open(f'{out_dir}/scene.json', 'w'))
print('water pieces', len(water), [round(p.area) for p in water], 'buildings', len(out['buildings']), 'roads', len(out['roads']), 'frame', [round(v) for v in frame.bounds])
