"""Paint the ground image for the Gimli map shot. Usage: python3 map_paint.py map_dir [debug]"""
import json, sys, math, random
from PIL import Image, ImageDraw
d = sys.argv[1]; D = json.load(open(f'{d}/scene.json'))
x0, y0, x1, y1 = D['frame']; N = 4096; S = N / (x1 - x0); H = int((y1 - y0) * S)
im = Image.new('RGB', (N, H), (226, 224, 196)); dr = ImageDraw.Draw(im)
P = lambda p: ((p[0] - x0) * S, (y1 - p[1]) * S)
random.seed(5)
for _ in range(14000):
    x, y = random.random() * N, random.random() * H; r = random.random() * 5 + 1
    dr.ellipse((x - r, y - r, x + r, y + r), fill=random.choice([(228, 217, 190), (238, 228, 204), (224, 213, 186)]))
for g in D['green']: dr.polygon([P(q) for q in g['pts']], fill=(176, 196, 160))
for w in D['water']: dr.polygon([P(q) for q in w['pts']], fill=(130, 170, 180))
for rl in D['rail']: dr.line([P(q) for q in rl['pts']], fill=(150, 140, 120), width=6)
for r in D['roads']:
    dr.line([P(q) for q in r['pts']], fill=(168, 140, 78), width=max(4, int(r['w'] * S * 1.7)))
    dr.line([P(q) for q in r['pts']], fill=(252, 248, 238), width=max(3, int(r['w'] * S * 1.0)))
for tx in D.get('taxi',[]): dr.line([P(q) for q in tx['pts']], fill=(150,150,150), width=max(6,int(18*S)))
for rw in D.get('runways',[]): dr.line([P(q) for q in rw['pts']], fill=(120,122,126), width=max(10,int(46*S)))
for b in D['buildings']: dr.polygon([P(q) for q in b['pts']], fill=(201, 188, 155))
if len(sys.argv) > 2:
    lat0, lon0 = D['center']; kx, ky = math.cos(math.radians(lat0)) * 111320, 110540
    for lat, lon in []:
        px, py = P(((lon - lon0) * kx, (lat - lat0) * ky)); dr.ellipse((px - 30, py - 30, px + 30, py + 30), fill=(255, 0, 0))
    im.resize((1024, int(1024 * H / N))).save(f'{d}/ground_debug.png')
im.save(f'{d}/ground.png'); print(im.size)
