/* Wait, What If? shared on-screen text kit. Load AFTER cast.js and BEFORE the scene script:
     <script src="../../cast/cast.js"></script>
     <script src="../../cast/kit.js"></script>
   Every function returns an SVG string for a 1080x1920 viewBox. Only window.KIT is global, so a scene keeps its own
   consts and wraps what it needs, e.g.
     const caption = t => KIT.caption(t, D.caps), chrome = t => KIT.chrome(t, TOTAL);
   Why this file exists: the retention numbers (stats.md) showed captions and end badges sitting under YouTube's own
   buttons. Use these helpers instead of copying caption/badge code from older story folders.

   SHORTS SAFE ZONE (YouTube covers these with its title, channel name and like/comment/share buttons):
     - nothing that matters below y=1480;
     - nothing that matters right of x=940 between y=900 and y=1700.
   KIT.fit() pulls a box back inside the safe area; tag() and stamp() use it on their own.
   There is NO follow/subscribe badge: the video ends within 1 s of the punchline and loops back to the first frame. */
(function (g) {
  const INK = '#1d1a2e', YEL = '#ffd23f', RED = '#ff4d4d', WHITE = '#ffffff';
  const cl = (v, a = 0, b = 1) => Math.max(a, Math.min(b, v));
  const back = x => { x = cl(x); const c = 1.7; return 1 + (c + 1) * Math.pow(x - 1, 3) + c * Math.pow(x - 1, 2); };
  const SAFE = { bottom: 1480, right: 940, rightTop: 900, rightBottom: 1700, side: 40, top: 130 };

  // Moves a box centred on (x, y), w wide and h tall, so all of it is inside the safe area. Returns [x, y].
  function fit(x, y, w, h) {
    y = Math.min(Math.max(y, SAFE.top + h / 2), SAFE.bottom - h / 2);
    let right = 1080 - SAFE.side;
    if (y + h / 2 > SAFE.rightTop && y - h / 2 < SAFE.rightBottom) right = SAFE.right;
    x = Math.min(Math.max(x, SAFE.side + w / 2), right - w / 2);
    return [x, y];
  }

  // The spoken words, one short phrase at a time. caps: [[start, end, text, highlight?], ...] (D.caps from the builder).
  // Sits at y=1060: below the props, above the cast's faces, well above YouTube's title strip; never wider than
  // about 780 px so it clears the button column. Stage the cast so no face is in y 970-1120 (see CAST.md "Faces").
  function caption(t, caps, opt = {}) {
    const c = caps.find(c => t >= c[0] && t < c[1]); if (!c) return '';
    const y = opt.y || 1060, k = back((t - c[0]) / .16), sz = Math.min(104, 740 / (c[2].length * .6));
    return `<g transform="translate(540 ${y}) scale(${k})"><text x="0" y="0" font-size="${sz}" text-anchor="middle" `
      + `fill="${c[3] ? YEL : WHITE}" stroke="${INK}" stroke-width="18" paint-order="stroke">${c[2]}</text></g>`;
  }

  // 3-5 word headline, two lines. Use it on the HOOK only (line 0), then fade it out with k.
  function headline(a, b, k = 1) {
    if (k <= 0) return '';
    return `<g opacity="${k}"><text x="540" y="230" font-size="84" text-anchor="middle" fill="${WHITE}" stroke="${INK}" stroke-width="12" paint-order="stroke" class="a">${a}</text>`
      + `<text x="540" y="330" font-size="92" text-anchor="middle" fill="${YEL}" stroke="${INK}" stroke-width="12" paint-order="stroke" class="a">${b}</text></g>`;
  }

  // Progress bar and channel pill along the top edge (the only part of the frame YouTube leaves alone).
  function chrome(t, total) {
    const p = cl(t / total);
    return `<rect x="0" y="0" width="1080" height="14" fill="${INK}" opacity=".5"/><rect x="0" y="0" width="${1080 * p}" height="14" fill="${YEL}"/>`
      + `<g transform="translate(540 92)"><rect x="-150" y="-34" width="300" height="56" rx="28" fill="${INK}" opacity=".85"/>`
      + `<text x="0" y="6" font-size="30" text-anchor="middle" fill="${YEL}">WAIT, WHAT IF?</text></g>`;
  }

  // A small label on a thing (PLASMA, THE SKIN?). Pulled inside the safe area automatically.
  function tag(x, y, txt, col = YEL, tc = INK, sz = 46, rot = -3, a = 1) {
    if (a <= 0) return '';
    const w = txt.length * sz * .62 + 50; [x, y] = fit(x, y, w + 20, sz * 1.5 + w * Math.abs(Math.sin(rot * Math.PI / 180)) + 20);
    return `<g transform="translate(${x} ${y}) rotate(${rot}) scale(${a})"><rect x="${-w / 2}" y="${-sz * .95}" width="${w}" height="${sz * 1.5}" rx="18" fill="${col}" stroke="${INK}" stroke-width="6"/>`
      + `<text x="0" y="${sz * .12}" font-size="${sz}" text-anchor="middle" fill="${tc}">${txt}</text></g>`;
  }

  // A big rubber stamp for the punchline or a number (DON'T TRY THIS). k is its pop-in scale (0..1+).
  function stamp(x, y, txt, k, rot = -8, col = RED, sz = 84) {
    if (k <= 0) return '';
    const w = Math.max(420, txt.length * sz * .52 + 80); [x, y] = fit(x, y, w * 1.02 + 30, 130 + w * Math.abs(Math.sin(rot * Math.PI / 180)) + 30);
    return `<g transform="translate(${x} ${y}) rotate(${rot}) scale(${k})"><rect x="${-w / 2}" y="-70" width="${w}" height="130" rx="22" fill="${WHITE}" fill-opacity=".94" stroke="${col}" stroke-width="12"/>`
      + `<text x="0" y="22" font-size="${sz}" class="a" text-anchor="middle" fill="${col}">${txt}</text></g>`;
  }

  // Debug only: draws the zones YouTube covers. Never leave it in a posted film.
  function zones() {
    return `<g opacity=".25" fill="${RED}"><rect x="0" y="${SAFE.bottom}" width="1080" height="${1920 - SAFE.bottom}"/>`
      + `<rect x="${SAFE.right}" y="${SAFE.rightTop}" width="${1080 - SAFE.right}" height="${SAFE.rightBottom - SAFE.rightTop}"/></g>`;
  }

  g.KIT = { SAFE, fit, caption, headline, chrome, tag, stamp, zones };
})(window);
