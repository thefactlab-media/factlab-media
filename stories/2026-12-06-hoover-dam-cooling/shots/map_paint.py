"""Paint the plateau-top map image (roads, buildings) for the Hoover map shot. Usage: python3 map_paint.py map_dir"""
import json, sys
from PIL import Image, ImageDraw
d = sys.argv[1]; D = json.load(open(f'{d}/scene.json'))
x0, y0, x1, y1 = D['frame']; N = 4096; S = N / (x1 - x0); H = int((y1 - y0) * S)
im = Image.new('RGB', (N, H), (233, 217, 184)); dr = ImageDraw.Draw(im)
P = lambda p: ((p[0] - x0) * S, (y1 - p[1]) * S)
import random; random.seed(3)
for _ in range(9000):  # light speckle so the rock top isn't flat
    x, y = random.random() * N, random.random() * H; r = random.random() * 6 + 1
    c = random.choice([(222, 203, 168), (240, 228, 200), (214, 190, 152)]); dr.ellipse((x - r, y - r, x + r, y + r), fill=c)
for r in D['roads']:
    if r['bridge']: continue
    dr.line([P(q) for q in r['pts']], fill=(150, 120, 90), width=max(3, int(r['w'] * S * 1.6)))
    dr.line([P(q) for q in r['pts']], fill=(250, 244, 230), width=max(2, int(r['w'] * S * 1.0)))
for b in D['buildings']: dr.polygon([P(q) for q in b['pts']], fill=(200, 180, 150))
im.save(f'{d}/ground.png'); print(im.size)
