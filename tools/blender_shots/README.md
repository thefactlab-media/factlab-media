# Blender shot templates (all channels)

Write a small JSON spec instead of a new Blender script. That saves most of the cost of a 3D shot:
no long script to write, no Blender errors to debug, and only one preview image to look at.

```bash
python3 tools/blender_shots/shot.py <story>/shots/<name>.json --preview      # ~10 s, writes shots/<name>/preview.png
python3 tools/blender_shots/shot.py <story>/shots/<name>.json > /tmp/shot.log 2>&1   # full render, f0001.png ...
```
- About 3 s a frame at the default quality, so a 6 s shot takes about 7 minutes. Run it in the background
  with the log in a file, and check on it every few minutes.
- To use more CPU, split the frames: `shot.py spec.json 1 72` and `shot.py spec.json 73 144` at the same time.
  Collapse uses physics, so each part re-runs the simulation from frame 1. That is quick, and the frames still match.
- Look at `preview.png` once (4 frames side by side). Change the spec if needed, then render.
- The frames land in `<story>/shots/<name>/f0001.png ...`. scene.html shows them the usual way
  (`setBg('shots/<name>/f'+pad(f)+'.png')`). With `"transparent": true` they are PNGs with alpha, to lay
  over a 2D drawing.
- Every option is described at the top of `shot.py`. Only `template`, `out` and `subject` are required.

## The five templates

| template | what happens | good for |
|---|---|---|
| `push_in` | camera slowly moves in (or out with `"reverse": true`); subject can `spin` | hero object, reveal, "this is the part that failed" |
| `orbit` | camera circles the subject | showing an object or machine from all sides |
| `collapse` | subject breaks into pieces and falls; `push` 0 crumbles, 3+ blows apart | bridges, buildings, dams, "what if it exploded" |
| `flyover` | camera flies low over scattered models toward the subject | landscapes, cities, planets, "imagine flying over..." |
| `walk_in` | animated character walks in, stops, turns to camera, plays a 2nd animation | the "what if" channel's character, any human-scale scene |

## When a template (or a clip) does not fit: make the shot yourself
Never force a template, a stock model or a real clip onto a moment it does not really show. A wrong-looking shot
is worse than none. Pick one, in this order:
1. A template with different settings (camera angle, size, props, push, gravity, transparent background).
2. A custom Blender script for that one shot (`shots/<name>.py`, using any of the free assets below).
3. Draw the moment in 2D in scene.html, which the builder renders here. Always fine, costs nothing extra.
Still at most ONE 3D shot a video. A shot can also mix both: render the 3D part with `"transparent": true`
and draw the background, effects ("BOOM", stink lines, arrows) and labels in 2D around it.

## Free assets (CC0: free for monetized videos, no credit needed, no login)

```bash
python3 tools/blender_shots/assets.py --list ph-model:bridge      # Poly Haven realistic models matching a word
python3 tools/blender_shots/assets.py --list ph-hdri:night        # skies / lighting
python3 tools/blender_shots/assets.py --list ph-tex:rock          # ground textures
python3 tools/blender_shots/assets.py --list kenney               # Kenney 3D cartoon packs
python3 tools/blender_shots/assets.py --list kenney:food-kit      # the models in one pack
```
Use the ref (e.g. `kenney:space-kit/rover`, `ph-model:wooden_crate_02`) directly as `subject`, a `props`
model or a `scatter` model. The files download on first use and are cached.

### Which look for which channel
- **Forgelore**: `"look": "real"`, Poly Haven models, skies and textures. Daylight skies:
  `kloofendal_48d_partly_cloudy_puresky` (default); `--list ph-hdri:overcast` for grey days.
- **After Lights Out**: `"look": "real"` with a night sky (`--list ph-hdri:night`, e.g. `dikhololo_night`,
  `cobblestone_street_night`, `creepy_bathroom` for indoors) and `"hdri_strength": 0.4`. Keep it dark.
- **"What if" channel**: `"look": "cartoon"` (bright flat colours and an ink outline) with Kenney models.
  - Characters: `kenney:mini-characters/character-male-a` ... `character-female-f`, `character-robot`,
    `character-alien`, `character-zombie`. They have these animations: idle, walk, sprint, jump, fall,
    crouch, sit, drive, die, pick-up, emote-yes, emote-no.
  - Useful packs: space-kit, food-kit, nature-kit, city-kit-suburban, city-kit-commercial, car-kit,
    furniture-kit, holiday-kit, survival-kit, watercraft-kit, train-kit.

Quaternius (`quaternius:<pack>/<model>`) also works, but it downloads from Google Drive, which often refuses
with "too many users". Try it once at most; if it fails, use Kenney.

## Example specs

```json
{"template": "collapse", "out": "shots/fall", "seconds": 6, "look": "real",
 "subject": "ph-model:<a model from --list>", "size": 8,
 "hdri": "ph-hdri:kloofendal_48d_partly_cloudy_puresky", "ground": "ph-tex:aerial_rocks_02",
 "collapse": {"at": 0.35, "push": 0.3}}
```
```json
{"template": "walk_in", "out": "shots/hero", "seconds": 5,
 "subject": "kenney:mini-characters/character-female-b", "size": 1.8, "walk": "walk", "then": "emote-no",
 "props": [{"model": "kenney:food-kit/burger-cheese", "at": [0.8, 0.6], "size": 0.5}],
 "sky": "#8fd3ff", "ground": "#7cc96b"}
```
