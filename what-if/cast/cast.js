/* Wait, What If? recurring cast. Load BEFORE the scene script:
     <script src="../../cast/cast.js"></script>
   Every function returns an SVG string. (x, y) is the point between the feet on the ground
   (for Q: the bottom of its dot). Options: {s: scale, mood, arms, t: time in s (idle bob + blinks),
   rot: degrees, flip: true to face left, look: -1..1 pupils left/right, talk: true flaps the mouth,
   hat: 'space' | 'hard' | 'party' | 'chef' (Gus and Fizz), tint: skin colour override}.
   Moods: happy, shock, gross, smug, cry, nervous, blank, dizzy, laugh, angry (Q also: eyeroll, wink).
   Arms: down, up, shrug, point, cover, wave, hold (hands together in front; CAST.hand() gives the spot).
   See cast/CAST.md. Nothing here is a global except window.CAST, so scenes can keep their own consts. */
(function (g) {
  const INK = '#1d1a2e', YEL = '#ffd23f', RED = '#ff4d4d', WHITE = '#ffffff';
  const cl = (v, a = 0, b = 1) => Math.max(a, Math.min(b, v));
  let uid = 0;

  // ---------- shared face ----------
  function blinkAt(t, off) { return ((t + off) % 3.4) < 0.11; }
  function eyes(xs, y, r, mood, t, off, look, lid) {
    const lx = look * r * 0.45;
    let s = '';
    const blink = blinkAt(t, off) && !['laugh', 'dizzy', 'gross', 'cry', 'wink'].includes(mood);
    xs.forEach((x, i) => {
      if (blink) { s += `<path d="M${x - r} ${y} h${2 * r}" stroke="${INK}" stroke-width="${r * 0.45}" stroke-linecap="round"/>`; return; }
      if (mood === 'laugh' || (mood === 'wink' && i === 0)) {
        s += `<path d="M${x - r} ${y + r * .3} q${r} ${-r * 1.4} ${2 * r} 0" stroke="${INK}" stroke-width="${r * .45}" fill="none" stroke-linecap="round"/>`; return; }
      if (mood === 'gross') {
        const d = i === 0 ? 1 : -1;
        s += `<path d="M${x - r * d} ${y - r * .7} l${r * 1.4 * d} ${r * .7} l${-r * 1.4 * d} ${r * .7}" stroke="${INK}" stroke-width="${r * .42}" fill="none" stroke-linecap="round" stroke-linejoin="round"/>`; return; }
      if (mood === 'cry') {
        s += `<path d="M${x - r} ${y - r * .2} q${r} ${r * 1.1} ${2 * r} 0" stroke="${INK}" stroke-width="${r * .42}" fill="none" stroke-linecap="round"/>`; return; }
      if (mood === 'dizzy') {
        const a = t * 9 + i;
        s += `<g transform="rotate(${a * 57} ${x} ${y})"><path d="M${x} ${y} m-${r * .2} 0 a${r * .2} ${r * .2} 0 1 1 ${r * .4} 0 a${r * .5} ${r * .5} 0 1 1 ${-r} 0 a${r * .85} ${r * .85} 0 1 1 ${r * 1.7} 0" stroke="${INK}" stroke-width="${r * .28}" fill="none" stroke-linecap="round"/></g>`; return; }
      if (mood === 'shock' || mood === 'nervous' || mood === 'eyeroll') {
        const big = mood === 'shock' ? 1.25 : 1;
        const py = mood === 'eyeroll' ? -r * .55 : 0, px = mood === 'nervous' ? r * .45 * (look || 1) : lx;
        s += `<circle cx="${x}" cy="${y}" r="${r * big}" fill="${WHITE}" stroke="${INK}" stroke-width="${r * .32}"/><circle cx="${x + px}" cy="${y + py}" r="${r * (mood === 'shock' ? .32 : .45)}" fill="${INK}"/>`;
        if (mood === 'eyeroll') s += `<path d="M${x - r * 1.1} ${y + r * .25} h${r * 2.2}" stroke="${INK}" stroke-width="${r * .35}" stroke-linecap="round"/>`;
        return; }
      // happy / smug / blank / angry: solid oval eyes with a shine
      s += `<ellipse cx="${x + lx}" cy="${y}" rx="${r * .62}" ry="${r * .9}" fill="${INK}"/><circle cx="${x + lx - r * .2}" cy="${y - r * .35}" r="${r * .22}" fill="${WHITE}"/>`;
      if (mood === 'smug') s += `<path d="M${x - r * 1.05} ${y - r * .05} h${r * 2.1} v${-r * 1.1} h${-r * 2.1}z" fill="${lid}"/><path d="M${x - r * 1.05} ${y - r * .05} h${r * 2.1}" stroke="${INK}" stroke-width="${r * .38}" stroke-linecap="round"/>`;
    });
    if (mood === 'angry') xs.forEach((x, i) => { const d = i === 0 ? 1 : -1; s += `<path d="M${x - r * 1.1 * d} ${y - r * 1.5} l${r * 2 * d} ${r * .7}" stroke="${INK}" stroke-width="${r * .42}" stroke-linecap="round"/>`; });
    if (mood === 'nervous' || mood === 'shock') xs.forEach((x, i) => { const d = i === 0 ? -1 : 1; s += `<path d="M${x - r * .9} ${y - r * 1.75 + (d > 0 ? 0 : 0)} q${r * .9} ${-r * .6} ${r * 1.8} 0" stroke="${INK}" stroke-width="${r * .32}" fill="none" stroke-linecap="round"/>`; });
    return s;
  }
  function mouth(x, y, w, mood, t, talk, tongue = '#ff7a8a') {
    const k = w;
    if (talk && ['happy', 'smug', 'nervous', 'blank', 'angry', 'eyeroll', 'wink'].includes(mood)) {
      const o = 0.25 + 0.75 * Math.abs(Math.sin(t * 11)) * (0.6 + 0.4 * Math.sin(t * 3.7));
      return `<path d="M${x - k * .55} ${y} q${k * .55} ${k * .95 * o + k * .1} ${k * 1.1} 0z" fill="${INK}" stroke="${INK}" stroke-width="${k * .14}" stroke-linejoin="round"/><ellipse cx="${x}" cy="${y + k * .45 * o}" rx="${k * .25}" ry="${k * .14 * o + 1}" fill="${tongue}"/>`;
    }
    switch (mood) {
      case 'shock': return `<ellipse cx="${x}" cy="${y + k * .12}" rx="${k * .26}" ry="${k * .36}" fill="${INK}"/>`;
      case 'gross': return `<path d="M${x - k * .5} ${y} q${k * .25} ${-k * .2} ${k * .5} 0 q${k * .25} ${k * .2} ${k * .5} 0" stroke="${INK}" stroke-width="${k * .14}" fill="none" stroke-linecap="round"/><path d="M${x - k * .05} ${y + k * .02} q${k * .18} ${k * .6} ${k * .36} 0" fill="#8fd16a" stroke="${INK}" stroke-width="${k * .1}"/>`;
      case 'smug': return `<path d="M${x - k * .4} ${y + k * .05} q${k * .45} ${k * .18} ${k * .8} ${-k * .22}" stroke="${INK}" stroke-width="${k * .14}" fill="none" stroke-linecap="round"/>`;
      case 'cry': { const w2 = Math.sin(t * 18) * k * .05; return `<path d="M${x - k * .45} ${y + k * .3} q${k * .45} ${-k * .7 + w2} ${k * .9} 0z" fill="${INK}" stroke="${INK}" stroke-width="${k * .12}" stroke-linejoin="round"/>`; }
      case 'nervous': { const w2 = Math.sin(t * 14) * k * .05; return `<path d="M${x - k * .5} ${y} l${k * .17} ${-k * .12 + w2} l${k * .17} ${k * .12} l${k * .17} ${-k * .12 - w2} l${k * .17} ${k * .12} l${k * .17} ${-k * .12}" stroke="${INK}" stroke-width="${k * .12}" fill="none" stroke-linecap="round" stroke-linejoin="round"/>`; }
      case 'blank': case 'eyeroll': return `<path d="M${x - k * .35} ${y} h${k * .7}" stroke="${INK}" stroke-width="${k * .14}" stroke-linecap="round"/>`;
      case 'dizzy': return `<path d="M${x - k * .4} ${y} q${k * .2} ${k * .25} ${k * .4} 0 q${k * .2} ${-k * .25} ${k * .4} 0" stroke="${INK}" stroke-width="${k * .13}" fill="none" stroke-linecap="round"/>`;
      case 'laugh': return `<path d="M${x - k * .55} ${y - k * .05} q${k * .55} ${k * 1.05} ${k * 1.1} 0z" fill="${INK}" stroke="${INK}" stroke-width="${k * .12}" stroke-linejoin="round"/><ellipse cx="${x}" cy="${y + k * .35}" rx="${k * .28}" ry="${k * .14}" fill="${tongue}"/>`;
      case 'angry': return `<path d="M${x - k * .4} ${y + k * .15} q${k * .4} ${-k * .3} ${k * .8} 0" stroke="${INK}" stroke-width="${k * .14}" fill="none" stroke-linecap="round"/>`;
      default: return `<path d="M${x - k * .5} ${y - k * .05} q${k * .5} ${k * .55} ${k} 0" stroke="${INK}" stroke-width="${k * .14}" fill="none" stroke-linecap="round"/>`;
    }
  }
  function extras(x, y, r, mood, t) { // sweat, tears, steam, stink lines around a head (centre x,y, radius r)
    let s = '';
    if (mood === 'nervous') { const d = (t * 1.3) % 1; s += `<path d="M${x + r * .95} ${y - r * .55 + d * r * .5} q${r * .14} ${r * .22} 0 ${r * .3} q${-r * .14} ${-r * .08} 0 ${-r * .3}z" fill="#7fd3ff" stroke="${INK}" stroke-width="${r * .05}" opacity="${1 - d * .6}"/>`; }
    if (mood === 'cry') [-1, 1].forEach(d => { const p = (t * 2) % 1; s += `<path d="M${x + d * r * .38} ${y + r * .05} q${d * r * .05} ${r * .5} ${d * r * .2} ${r * .55 + p * r * .2}" stroke="#4aa3ff" stroke-width="${r * .12}" fill="none" stroke-linecap="round" opacity=".9"/>`; });
    if (mood === 'angry') [-1, 1].forEach(d => { const p = (t * 1.6) % 1; s += `<path d="M${x + d * r * .9} ${y - r * (1 + p * .5)} q${d * r * .15} ${-r * .12} 0 ${-r * .25} q${-d * r * .15} ${-r * .12} 0 ${-r * .25}" stroke="#fff" stroke-width="${r * .08}" fill="none" stroke-linecap="round" opacity="${1 - p}"/>`; });
    if (mood === 'gross') [-1, 0, 1].forEach(d => { const p = (t * 1.2 + d * .3) % 1; s += `<path d="M${x + d * r * .5} ${y - r * 1.15 - p * r * .4} q${r * .12} ${-r * .12} 0 ${-r * .24} q${-r * .12} ${-r * .12} 0 ${-r * .24}" stroke="#7bc950" stroke-width="${r * .07}" fill="none" stroke-linecap="round" opacity="${1 - p}"/>`; });
    if (mood === 'dizzy') for (let i = 0; i < 3; i++) { const a = t * 4 + i * 2.09; s += star(x + Math.cos(a) * r * .9, y - r * 1.05 + Math.sin(a) * r * .18, r * .13, YEL); }
    return s;
  }
  function star(x, y, r, c) { let p = ''; for (let i = 0; i < 10; i++) { const a = -Math.PI / 2 + i * Math.PI / 5, rr = i % 2 ? r * .45 : r; p += (i ? 'L' : 'M') + (x + Math.cos(a) * rr).toFixed(1) + ' ' + (y + Math.sin(a) * rr).toFixed(1); } return `<path d="${p}z" fill="${c}" stroke="${INK}" stroke-width="${r * .18}" stroke-linejoin="round"/>`; }

  // ---------- arms ----------
  // returns [elbow, hand] offsets from the shoulder for the right arm (mirror for left)
  function armPose(pose, side, t, len) {
    const L = len;
    const P = {
      down: [[L * .25, L * .5], [L * .2, L * 1.0]],
      up: [[L * .45, -L * .45], [L * .55, -L * 1.0 + Math.sin(t * 9 + side) * L * .05]],
      shrug: [[L * .55, L * .15], [L * .95, -L * .3]],
      point: side > 0 ? [[L * .6, -L * .05], [L * 1.15, -L * .2]] : [[L * .25, L * .5], [L * .2, L * 1.0]],
      cover: [[L * .45, L * .3], [-L * .05 * side, -L * .55]],
      wave: side > 0 ? [[L * .6, -L * .35], [L * .55 + Math.sin(t * 10) * L * .2, -L * .95]] : [[L * .25, L * .5], [L * .2, L * 1.0]],
      hold: [[L * .4, L * .45], [-L * .05, L * .55]],
    };
    return P[pose] || P.down;
  }
  function arm(sx, sy, side, pose, t, len, sleeve, skin, w, coverY) {
    let [e, h] = armPose(pose, side, t, len);
    if (pose === 'cover' && coverY !== undefined) h = [h[0], coverY - sy];
    const ex = sx + e[0] * side, ey = sy + e[1];
    let hx = sx + h[0] * side, hy = sy + h[1];
    if (pose === 'cover') hx = sx * 0.32;
    const d = `M${sx} ${sy} Q${ex} ${ey} ${hx} ${hy}`;
    return { svg: `<path d="${d}" stroke="${INK}" stroke-width="${w + 12}" fill="none" stroke-linecap="round"/><path d="${d}" stroke="${sleeve}" stroke-width="${w}" fill="none" stroke-linecap="round"/><circle cx="${hx}" cy="${hy}" r="${w * .62}" fill="${skin}" stroke="${INK}" stroke-width="6"/>`, hx, hy };
  }

  // ---------- hats ----------
  function hat(kind, x, y, r) {
    if (kind === 'space') return `<circle cx="${x}" cy="${y}" r="${r * 1.45}" fill="#bfe8ff" fill-opacity=".28" stroke="${INK}" stroke-width="9"/><path d="M${x - r * .9} ${y - r * .85} q${r * .4} ${-r * .35} ${r * .9} ${-r * .38}" stroke="#fff" stroke-width="${r * .12}" fill="none" stroke-linecap="round" opacity=".85"/><rect x="${x - r * 1.05}" y="${y + r * 1.2}" width="${r * 2.1}" height="${r * .32}" rx="${r * .14}" fill="#d9dde8" stroke="${INK}" stroke-width="7"/>`;
    if (kind === 'hard') return `<path d="M${x - r * 1.05} ${y - r * .45} q0 ${-r * .95} ${r * 1.05} ${-r * .95} q${r * 1.05} 0 ${r * 1.05} ${r * .95}z" fill="${YEL}" stroke="${INK}" stroke-width="8"/><rect x="${x - r * 1.25}" y="${y - r * .55}" width="${r * 2.5}" height="${r * .22}" rx="${r * .1}" fill="${YEL}" stroke="${INK}" stroke-width="7"/><path d="M${x} ${y - r * 1.4} v${r * .85}" stroke="${INK}" stroke-width="7"/>`;
    if (kind === 'party') return `<path d="M${x - r * .45} ${y - r * .82} L${x + r * .1} ${y - r * 1.9} L${x + r * .55} ${y - r * .72}z" fill="#ff5fa2" stroke="${INK}" stroke-width="7" stroke-linejoin="round"/><circle cx="${x + r * .1}" cy="${y - r * 1.92}" r="${r * .16}" fill="${YEL}" stroke="${INK}" stroke-width="6"/><circle cx="${x}" cy="${y - r * 1.15}" r="${r * .08}" fill="#fff"/>`;
    if (kind === 'chef') return `<rect x="${x - r * .6}" y="${y - r * 1.1}" width="${r * 1.2}" height="${r * .45}" fill="#fff" stroke="${INK}" stroke-width="7"/><path d="M${x - r * .6} ${y - r * 1.05} c${-r * .6} 0 ${-r * .6} ${-r * .9} ${0} ${-r * .8} c0 ${-r * .5} ${r * 1.2} ${-r * .5} ${r * 1.2} 0 c${r * .6} ${-r * .1} ${r * .6} ${r * .8} 0 ${r * .8}z" fill="#fff" stroke="${INK}" stroke-width="7"/>`;
    return '';
  }
  function wrap(x, y, o, inner) {
    const s = o.s || 1, rot = o.rot || 0, fx = o.flip ? -1 : 1;
    return `<g transform="translate(${x} ${y}) rotate(${rot}) scale(${s * fx} ${s})">${inner}</g>`;
  }

  // ---------- GUS: the test subject (always the one the what-if happens to) ----------
  function gus(x, y, o = {}) {
    const t = o.t || 0, mood = o.mood || 'happy', pose = o.arms || 'down', look = o.look || 0;
    const skin = o.tint || (mood === 'gross' ? '#c6e39a' : '#f6c99b');
    const bob = Math.sin(t * 5.2) * 5, sq = 1 + Math.sin(t * 5.2) * .015;
    const hy = -345 + bob, id = 'gs' + (uid++);
    let s = `<ellipse cx="0" cy="4" rx="95" ry="14" fill="${INK}" opacity=".18"/>`;
    // legs + sneakers
    s += `<path d="M-32 -120 L-36 -22 M32 -120 L36 -22" stroke="${INK}" stroke-width="40" stroke-linecap="round"/><path d="M-32 -120 L-36 -22 M32 -120 L36 -22" stroke="${skin}" stroke-width="26" stroke-linecap="round"/>`;
    s += [-1, 1].map(d => `<path d="M${d * 36 - 30} -2 q0 -34 ${30 + d * 4} -34 q${32 - d * 4} 0 ${36} 30 z" fill="${RED}" stroke="${INK}" stroke-width="7" stroke-linejoin="round"/><path d="M${d * 36 - 32} -2 h${66}" stroke="#fff" stroke-width="9" stroke-linecap="round"/>`).join('');
    // shorts
    s += `<path d="M-74 -165 h148 l6 62 h-66 l-8 -22 l-8 22 h-66z" fill="#3a5bd9" stroke="${INK}" stroke-width="7" stroke-linejoin="round"/>`;
    // body: striped tee
    const by = -268 + bob * .6;
    s += `<g transform="translate(0 ${by}) scale(1 ${sq})"><clipPath id="${id}"><rect x="-86" y="-10" width="172" height="118" rx="44"/></clipPath>`;
    s += `<rect x="-86" y="-10" width="172" height="118" rx="44" fill="#fff"/><g clip-path="url(#${id})">${[8, 40, 72].map(v => `<rect x="-90" y="${v}" width="180" height="15" fill="#4aa3ff"/>`).join('')}</g>`;
    s += `<rect x="-86" y="-10" width="172" height="118" rx="44" fill="none" stroke="${INK}" stroke-width="7"/><circle cx="40" cy="22" r="17" fill="${YEL}" stroke="${INK}" stroke-width="5"/><text x="40" y="30" font-size="21" text-anchor="middle" fill="${INK}" font-family="Poppins, Pop, sans-serif" font-weight="700">1</text></g>`;
    // arms (behind head, in front of body)
    const cy = hy + 46; // cover = hands over the mouth
    const A = [-1, 1].map(d => arm(d * 72, by + 14, d, pose, t, 105, '#fff', skin, 30, cy));
    // head
    s += A.map(a => a.svg).join('');
    s += `<circle cx="-92" cy="${hy + 5}" r="24" fill="${skin}" stroke="${INK}" stroke-width="7"/><circle cx="92" cy="${hy + 5}" r="24" fill="${skin}" stroke="${INK}" stroke-width="7"/>`;
    s += `<circle cx="0" cy="${hy}" r="96" fill="${skin}" stroke="${INK}" stroke-width="8"/>`;
    // hair tuft + curl
    s += `<path d="M-58 ${hy - 70} q20 -40 58 -30 q30 -32 64 4 q-36 -6 -50 16 q-30 -14 -72 10z" fill="#6b3f26" stroke="${INK}" stroke-width="6" stroke-linejoin="round"/><path d="M8 ${hy - 98} q-6 -40 26 -44 q24 -2 18 22 q-6 18 -22 8" stroke="${INK}" stroke-width="16" fill="none" stroke-linecap="round"/><path d="M8 ${hy - 98} q-6 -40 26 -44 q24 -2 18 22 q-6 18 -22 8" stroke="#6b3f26" stroke-width="7" fill="none" stroke-linecap="round"/>`;
    s += `<circle cx="-56" cy="${hy + 30}" r="15" fill="#ff8fa3" opacity=".55"/><circle cx="56" cy="${hy + 30}" r="15" fill="#ff8fa3" opacity=".55"/>`;
    s += eyes([-34, 34], hy - 8, 17, mood, t, 0.3, look, skin);
    s += `<path d="M-6 ${hy + 10} q8 14 0 22" stroke="${INK}" stroke-width="6" fill="none" stroke-linecap="round"/>`;
    s += mouth(0, hy + 50, 58, mood, t, o.talk);
    if (mood === 'happy' && !o.talk) s += `<rect x="-10" y="${hy + 53}" width="20" height="13" rx="3" fill="#fff" stroke="${INK}" stroke-width="4"/>`;
    s += extras(0, hy, 96, mood, t);
    if (pose === 'cover') s += A.map(a => `<circle cx="${a.hx}" cy="${a.hy}" r="19" fill="${skin}" stroke="${INK}" stroke-width="6"/>`).join('');
    s += hat(o.hat, 0, hy, 96);
    return wrap(x, y, o, s);
  }

  // ---------- DR. FIZZ: the nervous scientist (says the real fact, then panics) ----------
  function fizz(x, y, o = {}) {
    const t = o.t || 0, mood = o.mood || 'nervous', pose = o.arms || 'down', look = o.look || 0;
    const skin = o.tint || (mood === 'gross' ? '#a9c779' : '#b97a4e');
    const bob = Math.sin(t * 4.4 + 1) * 4, hy = -470 + bob;
    let s = `<ellipse cx="0" cy="4" rx="90" ry="13" fill="${INK}" opacity=".18"/>`;
    s += `<path d="M-24 -190 L-26 -20 M24 -190 L26 -20" stroke="${INK}" stroke-width="34" stroke-linecap="round"/><path d="M-24 -190 L-26 -20 M24 -190 L26 -20" stroke="#3b3f58" stroke-width="21" stroke-linecap="round"/>`;
    s += [-1, 1].map(d => `<ellipse cx="${d * 34}" cy="-12" rx="34" ry="15" fill="${INK}"/>`).join('');
    // lab coat
    const cy = -390 + bob * .5;
    s += `<path d="M-60 ${cy} Q-70 ${cy + 120} -92 -150 L-8 -150 L0 ${cy + 70} L8 -150 L92 -150 Q70 ${cy + 120} 60 ${cy} Q0 ${cy - 26} -60 ${cy}z" fill="#f4f6fb" stroke="${INK}" stroke-width="7" stroke-linejoin="round"/>`;
    s += `<path d="M-24 ${cy - 8} L0 ${cy + 64} L24 ${cy - 8}z" fill="#9fd4ff" stroke="${INK}" stroke-width="6" stroke-linejoin="round"/><path d="M0 ${cy + 4} l-8 12 l8 46 l8 -46z" fill="${RED}" stroke="${INK}" stroke-width="4" stroke-linejoin="round"/>`;
    s += `<rect x="30" y="${cy + 70}" width="26" height="34" rx="4" fill="#dfe6f2" stroke="${INK}" stroke-width="5"/><path d="M36 ${cy + 64} v14 M46 ${cy + 64} v14" stroke="${RED}" stroke-width="5" stroke-linecap="round"/>`;
    const coverY = hy + 52;
    const A = [-1, 1].map(d => arm(d * 56, cy + 14, d, pose, t, 120, '#f4f6fb', skin, 26, coverY));
    s += A.map(a => a.svg).join('');
    // clipboard in the left hand unless both hands are busy
    if (!['up', 'cover', 'shrug', 'hold'].includes(pose)) { const h = A[0]; s += `<g transform="translate(${h.hx - 30} ${h.hy - 70}) rotate(-8)"><rect x="-38" y="0" width="76" height="98" rx="8" fill="#c98f52" stroke="${INK}" stroke-width="6"/><rect x="-28" y="12" width="56" height="74" fill="#fff" stroke="${INK}" stroke-width="4"/><path d="M-18 30 h36 M-18 46 h36 M-18 62 h22" stroke="#9aa3b8" stroke-width="5" stroke-linecap="round"/><rect x="-14" y="-6" width="28" height="14" rx="4" fill="#9aa3b8" stroke="${INK}" stroke-width="4"/></g><circle cx="${h.hx}" cy="${h.hy}" r="16" fill="${skin}" stroke="${INK}" stroke-width="6"/>`; }
    // neck + head
    s += `<rect x="-16" y="${hy + 62}" width="32" height="30" fill="${skin}" stroke="${INK}" stroke-width="6"/>`;
    // wild hair behind
    const puff = (px, py, r) => `<circle cx="${px}" cy="${py}" r="${r}" fill="#eef0ff" stroke="${INK}" stroke-width="7"/>`;
    const wob = k => Math.sin(t * 6 + k) * 3;
    s += puff(-74, hy - 18 + wob(1), 34) + puff(74, hy - 18 + wob(2), 34) + puff(-52, hy - 66 + wob(3), 38) + puff(52, hy - 66 + wob(4), 38) + puff(0, hy - 86 + wob(5), 42);
    s += `<ellipse cx="0" cy="${hy}" rx="70" ry="84" fill="${skin}" stroke="${INK}" stroke-width="8"/>`;
    s += `<path d="M-66 ${hy - 38} q20 -36 66 -40 q46 4 66 40 q-34 -18 -66 -16 q-32 -2 -66 16z" fill="#eef0ff" stroke="${INK}" stroke-width="6"/>`;
    // big glasses: eyes live inside the lenses
    const ey = hy - 4;
    s += `<circle cx="-31" cy="${ey}" r="29" fill="#fff" stroke="${INK}" stroke-width="7"/><circle cx="31" cy="${ey}" r="29" fill="#fff" stroke="${INK}" stroke-width="7"/><path d="M-3 ${ey - 4} h6" stroke="${INK}" stroke-width="7"/>`;
    s += eyes([-31, 31], ey, 13, mood === 'happy' || mood === 'smug' ? mood : mood, t, 1.7, look, '#fff');
    s += `<path d="M-46 ${ey - 25} l-4 -4 M46 ${ey - 25} l4 -4" stroke="#fff" stroke-width="6" stroke-linecap="round" opacity=".9"/>`;
    s += `<path d="M-30 ${hy + 34} q30 -14 60 0 q-12 10 -30 4 q-18 6 -30 -4z" fill="#eef0ff" stroke="${INK}" stroke-width="5" stroke-linejoin="round"/>`;
    s += mouth(0, hy + 56, 46, mood, t, o.talk);
    s += extras(0, hy, 84, mood, t);
    if (pose === 'cover') s += A.map(a => `<circle cx="${a.hx}" cy="${a.hy}" r="17" fill="${skin}" stroke="${INK}" stroke-width="6"/>`).join('');
    s += hat(o.hat, 0, hy - 20, 84);
    return wrap(x, y, o, s);
  }

  // ---------- Q: the host, a sarcastic question mark (the narrator's face; hook and punchline) ----------
  function q(x, y, o = {}) {
    const t = o.t || 0, mood = o.mood || 'smug', pose = o.arms || 'down', look = o.look || 0;
    const fl = Math.sin(t * 3.1) * 12, tilt = Math.sin(t * 2.3) * 3;
    const C = o.color || YEL;
    let s = `<ellipse cx="0" cy="4" rx="${62 - fl * .8}" ry="11" fill="${INK}" opacity=".16"/>`;
    s += `<g transform="translate(0 ${-fl - 14}) rotate(${tilt} 0 -200)">`;
    // dot
    s += `<circle cx="0" cy="-46" r="38" fill="${C}" stroke="${INK}" stroke-width="8"/><circle cx="-12" cy="-58" r="9" fill="#fff" opacity=".7"/>`;
    // hook: ink stroke under a yellow stroke = thick outline
    const hook = 'M0 -128 L0 -168 C0 -205 82 -215 82 -290 C82 -350 40 -378 -2 -378 C-50 -378 -84 -350 -86 -300';
    s += `<path d="${hook}" stroke="${INK}" stroke-width="122" fill="none" stroke-linecap="round" stroke-linejoin="round"/><path d="${hook}" stroke="${C}" stroke-width="106" fill="none" stroke-linecap="round" stroke-linejoin="round"/>`;
    s += `<path d="M-112 -300 C-110 -330 -96 -352 -76 -368" stroke="#fff" stroke-width="12" fill="none" stroke-linecap="round" opacity=".55"/>`;
    // arms from the stem
    const armL = { down: [-46, -108, -70, -70], up: [-46, -150, -86, -215], shrug: [-46, -140, -98, -180], point: [-46, -108, -70, -70], cover: [-46, -140, -40, -275], wave: [-46, -108, -70, -70], hold: [-46, -130, -12, -112] }[pose] || [-46, -108, -70, -70];
    const armR = { down: [46, -108, 70, -70], up: [46, -150, 86, -215], shrug: [46, -140, 98, -180], point: [46, -150, 140, -175], cover: [46, -150, 74, -235], wave: [46, -150, 74 + Math.sin(t * 10) * 18, -225], hold: [46, -130, 12, -112] }[pose] || [46, -108, 70, -70];
    [armL, armR].forEach(a => { const d = `M${a[0] * .6} ${a[1] + 10} L${a[2]} ${a[3]}`; s += `<path d="${d}" stroke="${INK}" stroke-width="24" stroke-linecap="round"/><path d="${d}" stroke="${C}" stroke-width="12" stroke-linecap="round"/><circle cx="${a[2]}" cy="${a[3]}" r="13" fill="${C}" stroke="${INK}" stroke-width="6"/>`; });
    // face on the top of the curl
    const fx = 4, fy = -382;
    s += eyes([fx - 27, fx + 27], fy - 10, 14, mood, t, 2.6, look, C);
    s += mouth(fx, fy + 24, 40, mood === 'eyeroll' ? 'blank' : mood, t, o.talk);
    s += extras(fx, fy, 70, mood, t);
    s += '</g>';
    return wrap(x, y, o, s);
  }

  // ---------- BLIP: Fizz's lab hamster in a crash helmet (small gag reactions in the corner) ----------
  function blip(x, y, o = {}) {
    const t = o.t || 0, mood = o.mood || 'happy', look = o.look || 0, pose = o.arms || 'down';
    const hop = Math.abs(Math.sin(t * 6)) * (o.hop ? 30 : 4);
    let s = `<ellipse cx="0" cy="3" rx="${56 - hop * .4}" ry="9" fill="${INK}" opacity=".18"/><g transform="translate(0 ${-hop})">`;
    s += `<ellipse cx="-26" cy="-10" rx="16" ry="10" fill="#f7b8a0" stroke="${INK}" stroke-width="5"/><ellipse cx="26" cy="-10" rx="16" ry="10" fill="#f7b8a0" stroke="${INK}" stroke-width="5"/>`;
    s += `<ellipse cx="0" cy="-58" rx="62" ry="54" fill="#f2a65a" stroke="${INK}" stroke-width="7"/><ellipse cx="0" cy="-42" rx="38" ry="32" fill="#fde3c0"/>`;
    const pw = pose === 'up' ? [[-44, -112], [44, -112]] : pose === 'cover' ? [[-14, -66], [14, -66]] : [[-30, -46], [30, -46]];
    s += pw.map(p => `<ellipse cx="${p[0]}" cy="${p[1]}" rx="11" ry="9" fill="#f7b8a0" stroke="${INK}" stroke-width="5"/>`).join('');
    s += `<circle cx="-46" cy="-108" r="17" fill="#f2a65a" stroke="${INK}" stroke-width="6"/><circle cx="46" cy="-108" r="17" fill="#f2a65a" stroke="${INK}" stroke-width="6"/><circle cx="-46" cy="-108" r="8" fill="#f7b8a0"/><circle cx="46" cy="-108" r="8" fill="#f7b8a0"/>`;
    // crash helmet
    s += `<path d="M-50 -92 q0 -52 50 -52 q50 0 50 52z" fill="${RED}" stroke="${INK}" stroke-width="6" stroke-linejoin="round"/><path d="M0 -144 v52" stroke="#fff" stroke-width="11"/><path d="M-50 -92 h100" stroke="${INK}" stroke-width="6" stroke-linecap="round"/>`;
    s += eyes([-20, 20], -70, 9, mood, t, 0.9, look, '#f2a65a');
    s += `<ellipse cx="0" cy="-56" rx="7" ry="5" fill="#ff7a8a" stroke="${INK}" stroke-width="3"/>`;
    s += mouth(0, -46, 26, mood, t, o.talk);
    if (mood === 'happy' && !o.talk) s += `<rect x="-7" y="-44" width="14" height="10" rx="2" fill="#fff" stroke="${INK}" stroke-width="3"/>`;
    s += `<path d="M-34 -52 l-22 -4 M-34 -46 l-22 4 M34 -52 l22 -4 M34 -46 l22 4" stroke="${INK}" stroke-width="3" stroke-linecap="round"/>`;
    s += extras(0, -70, 52, mood, t);
    s += '</g>';
    return wrap(x, y, o, s);
  }

  // where a held prop goes (for arms:'hold'), in scene coordinates
  function hand(who, x, y, o = {}) {
    const s = o.s || 1, f = o.flip ? -1 : 1;
    const P = { gus: [0, -170], fizz: [0, -320], q: [0, -126], blip: [0, -46] }[who] || [0, 0];
    return [x + P[0] * s * f, y + P[1] * s];
  }
  // speech bubble with a few words (keep to 1-3 words: the narrator does the talking)
  function bubble(x, y, txt, o = {}) {
    const k = o.k === undefined ? 1 : o.k, sz = o.size || 54; if (k <= 0) return '';
    const w = Math.max(160, txt.length * sz * .6 + 70), h = sz * 1.8, tx = o.tail || -1;
    return `<g transform="translate(${x} ${y}) scale(${k})"><path d="M${-w / 2} ${-h / 2} h${w} v${h} h${-w / 2 + 50} l${-30 * tx - 30} 46 l10 -46 h${-w / 2 + 20} z" transform="translate(0 0)" fill="#fff" stroke="${INK}" stroke-width="8" stroke-linejoin="round"/><text x="0" y="${sz * .35}" font-size="${sz}" text-anchor="middle" fill="${INK}" font-family="Poppins, Pop, sans-serif" font-weight="700">${txt}</text></g>`;
  }

  g.CAST = { gus, fizz, q, blip, hand, bubble, star, INK, YEL, RED,
    NAMES: { gus: 'Gus', fizz: 'Dr. Fizz', q: 'Q', blip: 'Blip' } };
})(typeof window !== 'undefined' ? window : globalThis);
