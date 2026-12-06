"""Turn the OSM extract into simple shapes in metres (JSON) for Blender."""
import xml.etree.ElementTree as ET, json, math
from shapely.geometry import LineString, Polygon, box, Point
from shapely.ops import polygonize, unary_union

r = ET.parse('/home/claude/map/qb.osm').getroot()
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

out = {"buildings": [], "roads": [], "rail": [], "water": [], "green": [], "bridge": [], "center": [lat0, lon0]}
WIDTH = {'motorway': 14, 'trunk': 12, 'primary': 10, 'secondary': 8, 'tertiary': 7, 'motorway_link': 7, 'trunk_link': 7,
         'primary_link': 6, 'residential': 6, 'unclassified': 6, 'service': 4}
for wid, (pts, t) in ways.items():
    if len(pts) < 2: continue
    if 'building' in t and len(pts) > 3:
        lv = t.get('building:levels'); h = float(lv) * 3.2 if lv and lv.replace('.', '').isdigit() else 7 + (int(wid) % 5) * 2
        out["buildings"].append({"pts": pts[:-1], "h": h})
    elif t.get('highway') in WIDTH:
        out["roads"].append({"pts": pts, "w": WIDTH[t['highway']], "bridge": t.get('bridge') in ('yes', 'cantilever', 'viaduct')})
    elif t.get('railway') == 'rail':
        out["rail"].append({"pts": pts})
    elif t.get('natural') == 'wood' or t.get('landuse') == 'grass' or t.get('leisure') == 'park':
        if len(pts) > 3 and pts[0] == pts[-1]:
            pg = Polygon(pts).buffer(0).intersection(frame)
            for g in (getattr(pg, 'geoms', None) or [pg]):
                if g.geom_type == 'Polygon' and g.area > 50: out["green"].append({"pts": list(g.exterior.coords)[:-1]})
    if t.get('name') == 'Pont de Québec' or (t.get('man_made') == 'bridge' and t.get('bridge') == 'cantilever'):
        out["bridge"].append({"pts": pts[:-1] if pts[0] == pts[-1] else pts})

# water: polygonize the river multipolygon outer ways (cut by the frame), keep pieces with no buildings in them
lines = [frame.exterior]
for rel in r.iter('relation'):
    t = {x.get('k'): x.get('v') for x in rel.iter('tag')}
    if t.get('natural') == 'water' or t.get('waterway') == 'riverbank':
        for m in rel.iter('member'):
            if m.get('type') == 'way' and m.get('ref') in ways and len(ways[m.get('ref')][0]) > 1:
                lines.append(LineString(ways[m.get('ref')][0]))
for wid, (pts, t) in ways.items():
    if t.get('natural') == 'water' and len(pts) > 3 and pts[0] == pts[-1]:
        out["water"].append({"pts": pts[:-1]})
cents = [Polygon(bd["pts"]).centroid for bd in out["buildings"] if len(bd["pts"]) > 2]
for poly in polygonize(unary_union([l.intersection(frame) if not l.equals(frame.exterior) else l for l in lines])):
    if poly.area < 20000: continue
    inside = sum(1 for c in cents if poly.contains(c))
    if inside == 0:
        out["water"].append({"pts": list(poly.exterior.coords)[:-1]})
out["frame"] = list(frame.bounds)
print({k: len(v) for k, v in out.items() if isinstance(v, list)}, "frame m:", [round(v) for v in frame.bounds])
json.dump(out, open('/home/claude/map/scene.json', 'w'))
