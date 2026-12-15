# Wait, What If? recurring cast

Four characters drawn in code (`cast.js`), reused in every video so viewers get to know them.
Never redraw them per video: call the helpers. Settings, props and any animal or object the topic needs are
still drawn new for each topic.

| who | call | role in a video |
|---|---|---|
| **Q** | `CAST.q(x,y,o)` | The host: a sarcastic yellow question mark. It IS the narrator's face. Opens the hook (close-up, `talk:true`) and delivers the punchline (eyeroll, smug, wink). |
| **Gus** | `CAST.gus(x,y,o)` | The test subject in the striped "#1" tee. Every what-if happens to him: he floats, gets stinky, turns into a button. Most of the escalation shots. |
| **Dr. Fizz** | `CAST.fizz(x,y,o)` | The nervous scientist with a clipboard. On the real-fact lines: points at a chart or diagram, says the fact (`talk:true`), then panics. At least one fact line per video. |
| **Blip** | `CAST.blip(x,y,o)` | Fizz's lab hamster in a crash helmet. Optional small reaction in a corner (shock, cry, laugh, `hop:true`), at most 3 shots a video. |

## How to load
In scene.html, before the scene's own `<script>`:
```html
<script src="../../cast/cast.js"></script>
```
(build_story.py writes scene_built.html in the story folder, so this path works for the build and previews.)
`cast.js` only adds `window.CAST`, so the scene keeps its own `INK`, `YEL` etc.

All on-screen TEXT (caption, hook headline, label tags, stamps, progress bar) comes from `kit.js`, loaded right after
`cast.js`: `<script src="../../cast/kit.js"></script>`, then in the scene
`const caption=t=>KIT.caption(t,D.caps), chrome=t=>KIT.chrome(t,TOTAL), headline=KIT.headline, tag=KIT.tag, stamp=KIT.stamp;`.
It keeps text out of the parts of the frame YouTube Shorts covers (below y=1480; right of x=940 between y=900 and 1700)
and has no follow badge on purpose. `KIT.zones()` draws those zones for a quick look; never leave it in a posted film.

## Faces (keep them out of the caption band, y 970-1120, and out of YouTube's zones)
Where the face sits for a character drawn with feet at y = F and scale s (measured from cast.js; Blip roughly):
| who | face from | face to | a placement that works |
|---|---|---|---|
| Gus | F - 400*s | F - 160*s | `CAST.gus(x,1650,{s:1.1})` puts the face at 1210-1475 |
| Dr. Fizz | F - 510*s | F - 290*s | `CAST.fizz(x,1700,{s:1})` puts the face at 1190-1410 |
| Q | F - 320*s | F - 260*s (eyes) | `CAST.q(x,1640,{s:.75})`; a big Q (s 1.8, F 1700) has its eyes at 1125-1230 |
| Blip | F - 150*s | F - 40*s | `CAST.blip(x,1560,{s:1.1})` |
Keep every face between y 1120 and 1480, and its right edge left of x 940 (Gus is about 280*s wide, Fizz 220*s).

## Options (all optional)
`(x, y)` is the ground point between the feet (for Q, the bottom of its dot). Heights at `s:1`: Gus ~460,
Dr. Fizz ~600, Q ~430, Blip ~150 px. Close-up = big `s` with the feet below the frame.
- `s` scale, `rot` degrees, `flip:true` face left, `t` the scene time (always pass it: idle bob and blinks)
- `mood`: happy, shock, gross (green face + stink lines), smug, cry (tears), nervous (sweat drop), blank,
  dizzy (spiral eyes + stars), laugh, angry; Q also eyeroll and wink
- `arms`: down, up, shrug, point (right arm), cover (hands over mouth), wave, hold (hands together;
  `CAST.hand('gus',x,y,o)` returns where to draw the held prop)
- `talk:true` flaps the mouth (use it on whoever "says" the line; the voice is still the one narrator)
- `look`: -1..1 moves the pupils left/right
- `hat` (Gus and Fizz): 'space' (bubble helmet), 'hard', 'party', 'chef'
- `tint`: skin colour override (e.g. turn Gus blue in the cold); `hop:true` for Blip; `color` for Q
- Extras: `CAST.bubble(x,y,'NOPE',{k, size, tail})` a 1-3 word speech bubble; `CAST.star(x,y,r,col)`

Example:
```js
F += CAST.q(540, 1500, {s:1.9, mood:'smug', arms:'wave', t, talk:true});       // hook close-up
F += CAST.gus(520, 1300, {s:1.5, mood: lt<1.2?'shock':'gross', arms:'cover', t, hat:'space'});
F += CAST.fizz(380, 1520, {s:1.3, mood:'nervous', arms:'point', t, talk:true});
F += CAST.blip(900, 1330, {s:.9, mood:'shock', t, flip:true, hop:true});
```

## Casting rules
- Hook: Q close-up, talking, motion at t=0. Punchline: Q again (or Q reacting next to Gus).
- Escalation: Gus suffers the what-if; change his mood and pose every line (never the same pose twice in a row).
- Fact lines: Dr. Fizz with a drawn chart, diagram or prop, plus the "REAL FACT"-style tag or stamp.
- Keep one narrator voice (one Gemini request). Characters never get their own voices; Q's mouth moves on the
  narrator lines, the others' only on the line they act out.
- Keep them on-model: don't recolour Gus's tee, Fizz's coat or Q, except a short gag (`tint`, gross, frozen).
- A topic about an animal or object still draws that animal or object new; the cast reacts to it.
