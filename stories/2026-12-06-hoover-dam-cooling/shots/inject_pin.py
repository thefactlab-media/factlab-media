"""Inline the map shot's pin positions (shots/mapshot/pin.json) into scene.html. Usage: python3 inject_pin.py story_dir"""
import json, re, sys
d = sys.argv[1]; pin = json.load(open(f'{d}/shots/mapshot/pin.json'))
pin = {k: [round(v[0], 4), round(v[1], 4)] for k, v in pin.items()}
s = open(f'{d}/scene.html').read()
s = re.sub(r'/\*PIN\*/.*?/\*END\*/', '/*PIN*/' + json.dumps(pin, separators=(',', ':')) + '/*END*/', s, flags=re.S)
open(f'{d}/scene.html', 'w').write(s); print(len(pin), 'pin frames')
