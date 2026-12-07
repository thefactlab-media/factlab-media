# Code-film example: Hyatt Regency walkways (Blueprint, vertical)

Forgelore test Short made 2026-12-07 with the Lemo-Opuscar Blueprint engine (53 s, 1080x1920, 24 fps).
NOT posted and not yet approved. It skips the Forgelore brand elements (Poppins captions, hook text,
FORGELORE mark, end line); add them before posting anything built this way.

- `draw.js`, `paper.js`: drawing engine and WebGL cyanotype compositor from github.com/lemomo-ai/lemo-opuscar
  (MIT, see LICENSE-draw-paper-MIT.txt), changed to W=1080, H=1920.
- `film.js`: this film (timeline, sheet, figures, camera, subtitles, sound events). `main.js` + `index.html`: the page.
- `lines.json`: narration (Kokoro af_heart). `music/score.py`: original score (sampler). `mix.py`: foley + voice + score.
- Fonts are fetched by `tools/fonts.sh` (OFL), not committed.

## Build (cloud session, 2 cores, no GPU)
```
git clone --depth 1 https://github.com/lemomo-ai/lemo-opuscar /home/claude/repos/lemo-opuscar
cd /home/claude/repos/lemo-opuscar && git config lemo.managed false
LEMO_OPUSCAR_HOME=$PWD sh plugin/skills/lemo-opuscar/scripts/setup.sh deps voice music     # ~5 min
# mux.sh needs ffmpeg 7+; the system one is 6.1:
python3 -m venv /home/claude/ffv && /home/claude/ffv/bin/pip -q install imageio-ffmpeg
mkdir -p /home/claude/bin && ln -sf /home/claude/ffv/lib/python3*/site-packages/imageio_ffmpeg/binaries/ffmpeg-linux-* /home/claude/bin/ffmpeg
export PATH=/home/claude/bin:$PATH LIB=/home/claude/repos/lemo-opuscar F=<this folder>
sh $F/tools/fonts.sh
$LIB/.venv/bin/python $LIB/core/tts/tts.py $F/lines.json $F/voices && $LIB/.venv/bin/python $LIB/core/tts/asr_check.py $F/lines.json $F/voices
cd $LIB && node core/render/events.mjs $F --size 1080x1920
$LIB/.venv/bin/python $F/music/score.py          # first run downloads VSCO 2 CE samples (414 MB, CC0)
$LIB/.venv/bin/python $F/mix.py                  # -> out/mix.wav (uses soxr; librosa is not installed)
node core/render/video.mjs $F --size 1080x1920 --fps 24 --workers 4 --out $F/out/video.mp4   # ~9 min, run in background
sh core/render/mux.sh $F/out/video.mp4 $F/out/mix.wav $F/one-changed-drawing.mp4 24 3      # -14 LUFS
```
Review stills: `node core/render/still.mjs $F 2 14 30 41 49 --size 1080x1920 --out $F/out/st`.
