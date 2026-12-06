"""Composite the map frames: sky gradient, Toronto-style two-line headline, pin label, caption, credits."""
import json, os
from PIL import Image, ImageDraw, ImageFont, ImageFilter

W, H, FPS = 1080, 1920, 30
POP = "/usr/share/fonts/truetype/google-fonts/Poppins-Bold.ttf"
MONO = "/usr/share/fonts/truetype/dejavu/DejaVuSansMono.ttf"
pin = json.load(open('/home/claude/map/pin.json'))
os.makedirs('/home/claude/map/comp2', exist_ok=True)
F = lambda p, s: ImageFont.truetype(p, s)
ease = lambda x: 1 - (1 - max(0, min(1, x))) ** 3

sky = Image.new('RGBA', (W, H))
d = ImageDraw.Draw(sky)
for y in range(H):
    k = min(1, y / 900)
    c = tuple(int(a + (b - a) * k) for a, b in zip((196, 214, 232), (246, 240, 228)))
    d.line([(0, y), (W, y)], fill=c + (255,))

def fit(d, text, size, maxw=980):
    f = F(POP, size)
    while d.textlength(text, font=f) > maxw: size -= 2; f = F(POP, size)
    return f

def headline(img, t):
    d = ImageDraw.Draw(img)
    a = ease(t / 0.25)
    f1 = fit(d, "QUÉBEC CITY, CANADA", 64)
    w1 = d.textlength("QUÉBEC CITY, CANADA", font=f1)
    d.text(((W - w1) / 2, 170 - 20 * (1 - a)), "QUÉBEC CITY, CANADA", font=f1, fill=(255, 255, 255, int(255 * a)), stroke_width=7, stroke_fill=(40, 40, 40, int(255 * a)))
    if t > 0.35:
        b = ease((t - 0.35) / 0.2)
        txt = "LONGEST CANTILEVER SPAN ON EARTH"
        f2 = fit(d, txt, 54, 900); w2 = d.textlength(txt, font=f2)
        bx0, by0 = (W - w2) / 2 - 22, 262
        layer = Image.new('RGBA', (W, H), (0, 0, 0, 0)); ld = ImageDraw.Draw(layer)
        ld.rounded_rectangle([bx0, by0, bx0 + w2 + 44, by0 + 84], 12, fill=(242, 193, 78, 255), outline=(40, 40, 40, 255), width=4)
        ld.text((bx0 + 22, by0 + 10), txt, font=f2, fill=(30, 30, 30, 255))
        s = 0.85 + 0.15 * b
        layer = layer.resize((int(W * s), int(H * s)))
        pad = Image.new('RGBA', (W, H), (0, 0, 0, 0)); pad.paste(layer, (int((W - W * s) / 2), int((262 + 42) * (1 - s))))
        img.alpha_composite(pad)

def tag(img, x, y, text, t):
    d = ImageDraw.Draw(img); f = F(POP, 34); w = d.textlength(text, font=f)
    a = int(255 * ease(t / 0.2))
    d.rounded_rectangle([x - w / 2 - 18, y - 74, x + w / 2 + 18, y - 22], 10, fill=(255, 255, 255, a), outline=(40, 40, 40, a), width=3)
    d.text((x - w / 2, y - 70), text, font=f, fill=(30, 30, 30, a))

def caption(img, t):
    d = ImageDraw.Draw(img); f = F(POP, 72)
    parts = [("BUILT TO CROSS THE ", (255, 255, 255)), ("ST. LAWRENCE", (255, 106, 26))]
    tot = sum(d.textlength(p, font=f) for p, _ in parts)
    while tot > 980: f = F(POP, f.size - 2); tot = sum(d.textlength(p, font=f) for p, _ in parts)
    x = (W - tot) / 2
    for p, c in parts:
        d.text((x, 1330), p, font=f, fill=c, stroke_width=8, stroke_fill=(30, 30, 30)); x += d.textlength(p, font=f)

for i in range(1, 106):
    t = (i - 1) / FPS
    fr = Image.open(f'/home/claude/map/frames2/f{i:04d}.png').convert('RGBA').resize((W, H), Image.LANCZOS)
    img = sky.copy(); img.alpha_composite(fr)
    headline(img, t)
    if i >= 47:
        px, py = pin[str(i)]; tag(img, px * W, py * H, "QUEBEC BRIDGE", (i - 47) / FPS)
    if t > 1.9: caption(img, t)
    d = ImageDraw.Draw(img)
    d.text((40, H - 60), "© OpenStreetMap contributors", font=F(MONO, 22), fill=(60, 60, 60))
    d.text((W - 200, H - 62), "FORGELORE", font=F(POP, 26), fill=(60, 60, 60))
    img.convert('RGB').save(f'/home/claude/map/comp2/f{i:04d}.jpg', quality=90)
print('ok')
