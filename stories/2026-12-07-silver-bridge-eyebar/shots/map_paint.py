"""Paint the ground image for the Silver Bridge map shot (winter-dusk palette). Usage: python3 map_paint.py map_dir [debug]"""
import json, sys, math, random
from PIL import Image, ImageDraw
d = sys.argv[1]; D = json.load(open(f'{d}/scene.json'))
x0, y0, x1, y1 = D['frame']; N = 4096; S = N / (x1 - x0); H = int((y1 - y0) * S)
im = Image.new('RGB', (N, H), (92, 96, 110)); dr = ImageDraw.Draw(im)
P = lambda p: ((p[0] - x0) * S, (y1 - p[1]) * S)
random.seed(5)
for _ in range(14000):
    x, y = random.random() * N, random.random() * H; r = random.random() * 5 + 1
    dr.ellipse((x - r, y - r, x + r, y + r), fill=random.choice([(86, 90, 104), (100, 104, 118), (82, 84, 98)]))
for g in D['green']: dr.polygon([P(q) for q in g], fill=(74, 84, 88))
for w in D['water']: dr.polygon([P(q) for q in w], fill=(38, 52, 80))
for rl in D['rail']: dr.line([P(q) for q in rl['pts']], fill=(60, 60, 72), width=6)
for r in D['roads']:
    dr.line([P(q) for q in r['pts']], fill=(58, 60, 74), width=max(4, int(r['w'] * S * 1.7)))
    dr.line([P(q) for q in r['pts']], fill=(196, 190, 186), width=max(3, int(r['w'] * S * 1.0)))
for b in D['buildings']: dr.polygon([P(q) for q in b['pts']], fill=(120, 116, 126))
if len(sys.argv) > 2:
    lat0, lon0 = D['center']; kx, ky = math.cos(math.radians(lat0)) * 111320, 110540
    for lat, lon in [(38.844583, -82.1383719)]:
        px, py = P(((lon - lon0) * kx, (lat - lat0) * ky)); dr.ellipse((px - 30, py - 30, px + 30, py + 30), fill=(255, 0, 0))
    im.resize((1024, int(1024 * H / N))).save(f'{d}/ground_debug.png')
im.save(f'{d}/ground.png'); print(im.size)
