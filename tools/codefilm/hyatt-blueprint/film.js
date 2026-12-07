// One Changed Drawing — timeline, sheet and figures. Vertical 1080×1920, 96 BPM.
import { W, H, g, f, ov, setCam, clear, nibs, line, text, textW, dim, arrow, LW, FONT, rect, circ, fillV, knock, hatch, S, cam, camMatrix, TAU } from './draw.js';
const clamp = (x, a = 0, b = 1) => Math.max(a, Math.min(b, x));
const lerp = (a, b, t) => a + (b - a) * t;
const seg = (t, a, b) => clamp((t - a) / (b - a));
const eo = t => 1 - Math.pow(1 - clamp(t), 3);
const eio = t => { t = clamp(t); return t < .5 ? 4 * t * t * t : 1 - Math.pow(-2 * t + 2, 3) / 2; };
export const BEAT = 60 / 96, BAR = BEAT * 4;
export const SW = 2200, SH = 3400;
export const T = { s1: 5.0, s2: 16.25, s3: 22.5, s4: 31.25, s5: 38.75, s6: 42.5, s7: 46.25, end: 53.5 };
export const DUR = T.end;
export const VO = { v1: .5, v2: 5.4, v3: 11.4, v4: 16.6, v5: 23.1, v5b: 27.9, v6: 31.6, v7: 43.75, v8: 47.5 };
const STAMP_T = 30.0, FAIL_T = 41.875, DROP_T = 42.55;
// ——— monotone camera tracks ———
function mono(keys) {
  const n = keys.length, xs = keys.map(k => k[0]), ys = keys.map(k => k[1]); const d = [], m = new Array(n).fill(0);
  for (let i = 0; i < n - 1; i++) d.push((ys[i + 1] - ys[i]) / (xs[i + 1] - xs[i]));
  for (let i = 1; i < n - 1; i++) m[i] = d[i - 1] * d[i] <= 0 ? 0 : (d[i - 1] + d[i]) / 2;
  for (let i = 0; i < n - 1; i++) { if (d[i] === 0) { m[i] = m[i + 1] = 0; continue; } const a = m[i] / d[i], b = m[i + 1] / d[i], s = a * a + b * b; if (s > 9) { const k = 3 / Math.sqrt(s); m[i] = k * a * d[i]; m[i + 1] = k * b * d[i]; } }
  return t => { if (t <= xs[0]) return ys[0]; if (t >= xs[n - 1]) return ys[n - 1]; let i = 0; while (t > xs[i + 1]) i++; const h = xs[i + 1] - xs[i], u = (t - xs[i]) / h, u2 = u * u, u3 = u2 * u; return (2 * u3 - 3 * u2 + 1) * ys[i] + (u3 - 2 * u2 + u) * h * m[i] + (-2 * u3 + 3 * u2) * ys[i + 1] + (u3 - u2) * h * m[i + 1]; };
}
const trk = keys => { const fs = [0, 1, 2].map(j => mono(keys.map(k => [k[0], k[1][j]]))); return t => fs.map(q => q(t)); };
const F2 = 1600, F1 = 600, RA = F2 - 40, RB = F2 + 40;   // figure centres; FIG. 2 rods A (roof → L4) and B (L4 → L2)
const CAMS = [
  [0, trk([[0, [RA + 30, 2262, 2.45]], [5, [RA + 26, 2268, 2.7]]])],
  [T.s1, trk([[T.s1, [1100, 1745, .55]], [10.8, [1100, 1700, .57]], [T.s2, [1100, 1600, .6]]])],
  [T.s2, trk([[T.s2, [650, 2430, 1.32]], [22.4, [640, 2440, 1.44]], [23.4, [640, 2440, 1.45]], [24.7, [1600, 2440, 1.45]], [T.s4, [1600, 2450, 1.5]]])],
  [T.s4, trk([[T.s4, [RB, 2690, 2.0]], [32.4, [RB, 2650, 2.0]], [34.0, [F2, 2330, 2.1]], [35.0, [F2, 2350, 2.0]], [36.6, [F2, 2440, 1.48]], [T.s5, [F2, 2445, 1.5]]])],
  [T.s5, trk([[T.s5, [RA + 26, 2268, 2.6]], [FAIL_T, [RA + 20, 2272, 2.95]], [T.s6, [RA + 20, 2272, 2.95]]])],
  [T.s6, trk([[T.s6, [1100, 1745, .55]], [T.s7, [1100, 1745, .57]]])],
  [T.s7, trk([[T.s7, [1100, 1745, .57]], [48.2, [1640, 3150, 1.0]], [51.6, [1640, 3160, 1.04]], [53.0, [1100, 1700, .48]], [T.end, [1100, 1700, .48]]])],
];
function camAt(t) {
  let c = CAMS[0][1]; for (const [t0, fn] of CAMS) if (t >= t0) c = fn; const [x, y, z] = c(t);
  let bx = 0, by = 0;   // camera bumps: stamp, pull-through, landing
  for (const [tb, a] of [[STAMP_T, 9], [FAIL_T, 6], [DROP_T + .62, 14]]) { const k = t - tb; if (k > 0 && k < .4) { const e = Math.exp(-k * 12) * Math.sin(k * 70); bx += e * a * .3; by += e * a; } }
  return { x: x + bx / z, y: y + by / z, z };
}
// ——— sheet furniture ———
const stag = (P, i, n, span = .4) => clamp((P - (i / Math.max(1, n)) * (1 - span)) / span);
function border(u = 1) {
  line(rect(46, 46, SW - 46, SH - 46), { w: LW.hair, closed: true, u: stag(u, 0, 2), nib: false });
  line(rect(80, 80, SW - 80, SH - 80), { w: LW.out * 1.3, closed: true, u: stag(u, 1, 2), nib: false });
  for (let i = 1; i < 6; i++) { const x = 80 + (SW - 160) * i / 6; line([[x, 46], [x, 80]], { w: LW.hair, nib: false }); line([[x, SH - 80], [x, SH - 46]], { w: LW.hair, nib: false }); }
  for (let i = 1; i < 8; i++) { const y = 80 + (SH - 160) * i / 8; line([[46, y], [80, y]], { w: LW.hair, nib: false }); line([[SW - 80, y], [SW - 46, y]], { w: LW.hair, nib: false }); }
  for (let i = 0; i < 6; i++) { const x = 80 + (SW - 160) * (i + .5) / 6; text(String(6 - i), x, 73, { size: 22, align: 'center', font: FONT.tech, v: .8 }); }
  for (let i = 0; i < 8; i++) { const y = 80 + (SH - 160) * (i + .5) / 8 + 8; text('HGFEDCBA'[i], 63, y, { size: 22, align: 'center', font: FONT.tech, v: .8 }); }
}
function header() {
  text('SKYWALK HANGER DETAIL', 170, 250, { size: 104, font: FONT.hand, ls: 8 });
  const w = textW('SKYWALK HANGER DETAIL', 104, FONT.hand, 8);
  line([[170, 280], [170 + w, 280]], { w: LW.out }); line([[170, 290], [170 + w, 290]], { w: LW.hair });
  text('HOTEL ATRIUM  ·  LEVEL 2 & LEVEL 4 WALKWAYS', 172, 340, { size: 30, font: FONT.tech, weight: 700, ls: 5 });
}
const TB = { x0: 1150, y0: 2980, x1: SW - 80, y1: SH - 80 };
function titleBlock(o = {}) {
  const { x0, y0, x1, y1 } = TB, rows = [y0, y0 + 86, y0 + 160, y0 + 230, y1], cm = x0 + 420;
  line(rect(x0, y0, x1, y1), { w: LW.out * 1.2, closed: true });
  for (let i = 1; i < rows.length - 1; i++) line([[x0, rows[i]], [x1, rows[i]]], { w: LW.det });
  line([[cm, rows[1]], [cm, rows[2]]], { w: LW.det });
  const lab = (s, x, y) => text(s, x + 10, y + 20, { size: 14, font: FONT.tech, v: .75, ls: 1.5 });
  lab('TITLE', x0, rows[0]); lab('DWG. NO.', x0, rows[1]); lab('REV.', cm, rows[1]); lab('REVISION', x0, rows[2]); lab('STATUS', x0, rows[3]);
  text('SKYWALK HANGER DETAIL', x0 + 20, rows[0] + 66, { size: 44, font: FONT.hand, ls: 3 });
  text('S-30', x0 + 20, rows[1] + 58, { size: 34, font: FONT.hand });
  text(o.rev ? '1' : '0', cm + 20, rows[1] + 58, { size: 34, font: FONT.hand });
  if (o.rev) text('REV. 1 — ONE ROD SPLIT INTO TWO', x0 + 20, rows[2] + 52, { size: 28, font: FONT.hand, u: o.rev });
  const st = o.status ?? 0;   // 0..1 strike + rewrite
  text('IN SERVICE', x0 + 22, rows[3] + 64, { size: 34, font: FONT.tech, weight: 700, ls: 5, v: st > 0 ? .55 : 1 });
  if (st > 0) {
    const w = textW('IN SERVICE', 34, FONT.tech, 5) + 10;
    line([[x0 + 16, rows[3] + 52], [x0 + 16 + w, rows[3] + 46]], { w: LW.det, u: seg(st, 0, .25) });
    text('COLLAPSED · 17 JUL 1981', x0 + 330, rows[3] + 64, { size: 36, font: FONT.hand, ls: 2, u: seg(st, .3, 1) });
  }
}
const NOTE_LIST = [['v1', 'WATCH THIS NUT.'], ['v2', 'KANSAS CITY, 1981. ABOUT 1,600 PEOPLE IN THE LOBBY.'], ['v3', 'L4 WALKWAY HANGS DIRECTLY OVER L2.'], ['v4', 'AS DESIGNED: ONE ROD, ONE WALKWAY PER NUT.'], ['v5', 'REV. 1: ROD SPLIT IN TWO. APPROVED.'], ['v6', 'TOP NUT NOW CARRIES BOTH WALKWAYS (2P).'], ['v7', '7:05 P.M.: BOTH WALKWAYS FELL.'], ['v8', '114 DEAD.']];
function notes(t) {
  const x0 = 170, y0 = 3010;
  text('GENERAL NOTES', x0, y0, { size: 24, font: FONT.tech, weight: 700, ls: 3 });
  line([[x0, y0 + 10], [x0 + 270, y0 + 10]], { w: LW.thin });
  let y = y0 + 46;
  NOTE_LIST.forEach(([id, s], i) => {
    const u = seg(t, VO[id] + .4, VO[id] + 2.2); if (u <= 0) return;
    text(`${i + 1}. ${s}`, x0, y + i * 36, { size: 22, font: FONT.hand, u, nib: false });
  });
}
// ——— FIG. A: atrium elevation ———
const ROOF = 560, FLOOR = 1800, L4 = 960, L2 = 1410, RODX = [560, 1100, 1640], XL = 200, XR = 2000;
function deck(y, dy, u, kink = 0) {   // walkway in elevation: deck + box beams at the rods
  const pts = [[XL + 40, y + dy], [1100, y + dy + kink], [XR - 40, y + dy]];
  const bot = pts.map(([x, yy]) => [x, yy + 50]);
  const poly = [...pts, ...bot.slice().reverse()];
  knock(poly); line(poly, { w: LW.out, closed: true, u });
  if (u >= 1) { hatch(poly, { sp: 12, v: .55 }); for (const rx of RODX) { const yy = y + dy + kink * (1 - Math.abs(rx - 1100) / 900) + 50; line(rect(rx - 34, yy, rx + 34, yy + 30), { w: LW.det, closed: true }); } }
  // railing
  if (u >= 1) { line(pts.map(([x, yy]) => [x, yy - 70]), { w: LW.thin }); for (let x = XL + 80; x < XR - 40; x += 120) { const k = kink * (1 - Math.abs(x - 1100) / 900); line([[x, y + dy + k], [x, y + dy + k - 70]], { w: LW.hair }); } }
}
function elevation(t, o) {
  const u = o.u || {};
  // floor + occupancy
  line([[XL - 40, FLOOR], [XR + 40, FLOOR]], { w: LW.out, u: u.floor ?? 1 });
  if ((u.floor ?? 1) >= 1) hatch(rect(XL - 40, FLOOR, XR + 40, FLOOR + 40), { sp: 14, v: .5 });
  for (const x of [XL, XR]) line([[x, ROOF - 40], [x, FLOOR]], { w: LW.out, u: u.walls ?? 1 });
  const uc = u.crowd ?? 1;
  if (uc > 0) {
    const xe = lerp(XL + 40, XR - 40, uc);
    line(rect(XL + 40, FLOOR - 58, xe, FLOOR), { w: LW.hair, closed: true, dash: 'hidden', nib: false });
    for (let i = 0; i < 150; i++) { const x = XL + 60 + ((i * 97.3) % 1 + i) * (1720 / 150), y = FLOOR - 16 - ((i * 37) % 3) * 18; if (x < xe) line(circ(x, y, 9, 12), { w: LW.det, v: .9, nib: false }); }
    if (uc >= 1) text('OCCUPIED: APPROX. 1,600 PEOPLE (TEA DANCE)', 1100, FLOOR + 96, { size: 34, font: FONT.hand, align: 'center', u: seg(t, VO.v2 + 2.6, VO.v2 + 4.0), nib: false });
  }
  text('LOBBY FLOOR', XL + 20, FLOOR - 64, { size: 26, font: FONT.tech, ls: 2, v: .85, u: u.floor ?? 1, nib: false });
  // roof
  const ur = u.roof ?? 1;
  line([[XL - 40, ROOF], [XR + 40, ROOF]], { w: LW.out, u: ur });
  if (ur >= 1) { hatch(rect(XL - 40, ROOF - 40, XR + 40, ROOF), { sp: 14, v: .5 }); line([[XL - 40, ROOF - 40], [XR + 40, ROOF - 40]], { w: LW.det }); text('ROOF FRAMING', XL + 20, ROOF - 60, { size: 26, font: FONT.tech, ls: 2, v: .85, nib: false }); }
  // hanger rods: upper (roof → L4) stay; lower (L4 → L2) move with the walkways
  const d4 = o.d4 || 0, d2 = o.d2 || 0, kink = o.kink || 0;
  RODX.forEach((x, i) => {
    const ui = stag(u.rods ?? 1, i, 3, .5);
    const tail = o.fail ? Math.min(L4 + 80, L4 + 80) : L4 + 80;
    line([[x, ROOF], [x, tail]], { w: LW.det, u: ui });
    line([[x, L4 + 80 + d4], [x, L2 + 80 + d2]], { w: LW.det, u: ui, nib: false });
  });
  if ((u.l4 ?? 1) > 0) deck(L4, d4, u.l4 ?? 1, kink);
  if ((u.l2 ?? 1) > 0) deck(L2, d2, u.l2 ?? 1, kink * .6);
  const ul = u.lab ?? 1;
  if (ul > 0 && !o.fail) {
    text('LEVEL 4 WALKWAY', XL + 60, L4 - 96, { size: 28, font: FONT.hand, u: ul, nib: false });
    text('LEVEL 2 WALKWAY', XL + 60, L2 - 96, { size: 28, font: FONT.hand, u: ul, nib: false });
    line([[1940, L4 - 20], [1940, L2 + 100]], { w: LW.hair, dash: 'center', u: ul, nib: false });
    text('L4 DIRECTLY OVER L2', 1920, (L4 + L2) / 2 + 40, { size: 24, font: FONT.tech, align: 'right', v: .85, u: ul, nib: false });
    text('HANGER RODS (TYP.)', 1640 + 24, 760, { size: 24, font: FONT.tech, v: .85, u: ul, nib: false });
  }
  text('FIG. A', 1100, 1990, { size: 54, font: FONT.hand, ls: 6, align: 'center', u: u.fig ?? 1, nib: false });
  text('ATRIUM ELEVATION', 1100, 2030, { size: 22, font: FONT.tech, ls: 5, align: 'center', u: u.fig ?? 1, nib: false });
}
// ——— FIG. 1 / FIG. 2: box beam-hanger rod connection (beam end in elevation) ———
const UB = 2150, LB = 2600, BH = 140;
function beamEnd(cx, y0, o = {}) {
  const xl = cx - 400, xr = cx + 110, u = o.u ?? 1, sag = o.sag || 0, sx = o.sagX ?? cx, tear = o.tear || 0, dy = o.dy || 0;
  const y = y0 + dy;
  const bot = []; for (let x = xr; x >= xl; x -= 8) { const e = Math.exp(-Math.pow((x - sx) / 70, 2)); bot.push([x, y + BH + sag * 46 * e]); }
  const brk = [[xl, y + BH], [xl - 16, y + BH * .62], [xl + 14, y + BH * .4], [xl, y]];   // break line
  const poly = [[xl, y], [xr, y], ...bot, ...brk.slice(1, -1)];
  knock(poly);
  line([[xl, y], [xr, y], [xr, y + BH]], { w: LW.out, u: clamp(u * 2) });
  // bottom flange, torn open when the nut pulls through
  if (tear > 0) { const gap = 46 * tear; line(bot.filter(p => p[0] > sx + gap), { w: LW.out, u: clamp(u * 2 - 1) }); line(bot.filter(p => p[0] < sx - gap), { w: LW.out, u: clamp(u * 2 - 1) }); }
  else line(bot, { w: LW.out, u: clamp(u * 2 - 1) });
  line(brk, { w: LW.thin, u: clamp(u * 2 - 1), nib: false });
  if (u >= 1) {
    const inner = []; for (const [x, yy] of bot) inner.push([x, yy - 16]);
    line([[xl, y + 16], [xr - 16, y + 16]], { w: LW.hair, dash: 'hidden', nib: false });
    line(inner.filter(p => p[0] < xr - 16), { w: LW.hair, dash: 'hidden', nib: false });
    line([[xr - 16, y + 16], [xr - 16, y + BH - 16]], { w: LW.hair, dash: 'hidden', nib: false });
    // walkway stringer resting on the beam, away from the rod
    const st = rect(xl + 10, y - 70, xl + 170, y); knock(st); line(st, { w: LW.det, closed: true }); hatch(st, { sp: 11, v: .6 });
  }
}
function rod(x, y0, y1, o = {}) {
  const u = o.u ?? 1, r = 9;
  line([[x - r, y0], [x - r, y1]], { w: LW.det, u, nib: o.nib }); line([[x + r, y0], [x + r, y1]], { w: LW.det, u, nib: false });
  if (u >= 1) { line([[x - r, y1], [x + r, y1]], { w: LW.det, nib: false }); for (const [a, b] of o.hidden || []) { knock(rect(x - r - 3, a, x + r + 3, b)); line([[x - r, a], [x - r, b]], { w: LW.hair, dash: 'hidden', nib: false }); line([[x + r, a], [x + r, b]], { w: LW.hair, dash: 'hidden', nib: false }); } }
  if (o.top && u > 0) line([[x - 22, y0 + 6], [x - 6, y0 - 8], [x + 6, y0 + 8], [x + 22, y0 - 6]], { w: LW.thin, nib: false });   // break
}
function nut(x, y, dir = 1, o = {}) {   // washer + hex nut; dir 1 = hanging below y, -1 = sitting on top of y
  const u = o.u ?? 1; if (u <= 0) return;
  const w0 = y, w1 = y + dir * 10, n1 = w1 + dir * 36;
  const W1 = rect(x - 50, Math.min(w0, w1), x + 50, Math.max(w0, w1)), N = rect(x - 34, Math.min(w1, n1), x + 34, Math.max(w1, n1));
  knock(W1); knock(N);
  line(W1, { w: LW.det, closed: true, u, nib: false }); line(N, { w: LW.out * .9, closed: true, u, nib: false });
  if (u >= 1) { line([[x - 12, Math.min(w1, n1)], [x - 12, Math.max(w1, n1)]], { w: LW.hair }); line([[x + 12, Math.min(w1, n1)], [x + 12, Math.max(w1, n1)]], { w: LW.hair }); }
}
function load(x, y, len, label, o = {}) {   // load arrow pointing down, ending at (x, y)
  const u = o.u ?? 1; if (u <= 0) return;
  const y0 = y - len, k = eo(u);
  line([[x, y0], [x, lerp(y0, y, k)]], { w: o.w ?? LW.out, nib: false });
  if (u >= 1) { arrow([x, y], [0, -1], 0, 34 * (o.s ?? 1), 12 * (o.s ?? 1)); text(label, x + (o.lx ?? 26), y0 + 40, { size: o.size ?? 46, font: FONT.hand, u: seg(u, .5, 1) * 0 + 1, nib: false }); }
}
function fig1(t, o) {
  const u = o.u ?? {}, cx = F1;
  beamEnd(cx, UB, { u: u.beams ?? 1 }); beamEnd(cx, LB, { u: u.beams ?? 1 });
  rod(cx, 1960, 2810, { u: u.rod ?? 1, top: true, hidden: [[UB, UB + BH], [LB, LB + BH]] });
  nut(cx, UB + BH, 1, { u: u.nuts ?? 1 }); nut(cx, LB + BH, 1, { u: u.nuts ?? 1 });
  if ((u.lab ?? 1) > 0) {
    text('TO ROOF', cx + 26, 1990, { size: 24, font: FONT.tech, v: .85, u: u.lab, nib: false });
    text('L4 BOX BEAM', cx - 330, UB + 82, { size: 26, font: FONT.hand, u: u.lab, nib: false });
    text('L2 BOX BEAM', cx - 330, LB + 82, { size: 26, font: FONT.hand, u: u.lab, nib: false });
    text('ONE CONTINUOUS ROD', cx + 40, 2470, { size: 26, font: FONT.hand, u: u.lab, nib: false });
  }
  load(cx - 120, UB + 2, 150, 'P', { u: u.p ?? 0, lx: -50 }); load(cx - 120, LB + 2, 150, 'P', { u: u.p ?? 0, lx: -50 });
  const ul = u.fig ?? 1;
  text('FIG. 1', cx, 2920, { size: 54, font: FONT.hand, ls: 6, align: 'center', u: ul, nib: false });
  text('AS DESIGNED', cx, 2958, { size: 22, font: FONT.tech, ls: 5, align: 'center', u: ul, nib: false });
  if ((o.strike ?? 0) > 0) {
    line([[cx - 130, 2900], [cx + 130, 2880]], { w: LW.det, u: seg(o.strike, 0, .4) });
    line([[cx - 110, 2950], [cx + 110, 2932]], { w: LW.det, u: seg(o.strike, .3, .6) });
    text('SUPERSEDED', cx + 150, 2900, { size: 30, font: FONT.hand, u: seg(o.strike, .55, 1), rot: -.08 });
  }
}
function fig2(t, o) {
  const u = o.u ?? {}, sag = o.sag || 0, tear = o.tear || 0, bdy = o.bdy || 0;
  beamEnd(F2, UB, { u: u.beams ?? 1, sag, sagX: RA, tear, dy: bdy }); beamEnd(F2, LB, { u: u.beams ?? 1, dy: bdy * 1.0 });
  // rod A: roof → under the L4 beam (stays when the beam falls)
  rod(RA, 1960, UB + BH + 70 + sag * 46, { u: u.rodA ?? 1, top: true, hidden: bdy > 0 ? [] : [[UB, UB + BH]] });
  nut(RA, UB + BH + sag * 46, 1, { u: u.nuts ?? 1 });
  // rod B: nut on top of the L4 beam → through the L2 beam
  rod(RB, UB - 60 + bdy, LB + BH + 70 + bdy, { u: u.rodB ?? 1, hidden: [[UB + bdy, UB + BH + bdy], [LB + bdy, LB + BH + bdy]] });
  nut(RB, UB + bdy, -1, { u: u.nuts ?? 1 }); nut(RB, LB + BH + bdy, 1, { u: u.nuts ?? 1 });
  if ((u.lab ?? 1) > 0 && !bdy) {
    text('ROD A (TO ROOF)', RA - 220, 1990, { size: 24, font: FONT.tech, v: .85, u: u.lab, nib: false });
    text('ROD B', RB + 30, UB - 110, { size: 24, font: FONT.tech, v: .85, u: u.lab, nib: false });
    text('L4 BOX BEAM', F2 - 330, UB + 82, { size: 26, font: FONT.hand, u: u.lab, nib: false });
    text('L2 BOX BEAM', F2 - 330, LB + 82, { size: 26, font: FONT.hand, u: u.lab, nib: false });
    if (!o.L || !o.L.p2) text('TWO RODS, OFFSET', RB + 40, 2470, { size: 26, font: FONT.hand, u: u.lab, nib: false });
  }
  const ul = u.fig ?? 1;
  if (!bdy) { text('FIG. 2', F2, 2920, { size: 54, font: FONT.hand, ls: 6, align: 'center', u: ul, nib: false }); text('REV. 1 · AS BUILT', F2, 2958, { size: 22, font: FONT.tech, ls: 5, align: 'center', u: ul, nib: false }); }
  // load path
  const L = o.L || {};
  load(F2 - 300, LB + 2, 150, 'P', { u: L.p2 ?? 0, lx: -50 });
  if ((L.flow ?? 0) > 0) {   // chevrons marching up rod B
    const y0 = LB - 10, y1 = UB + 20, n = 6;
    for (let i = 0; i < n; i++) {
      const ph = ((i / n) + t * .9) % 1, y = lerp(y0, y1, ph), a = clamp(L.flow * 3 - i * .3) * Math.sin(ph * Math.PI);
      if (a > .05) line([[RB + 26, y + 18], [RB + 46, y], [RB + 66, y + 18]], { w: LW.det, v: a, nib: false });
    }
    if (L.flow > .3) text('P', RB + 84, (y0 + y1) / 2 + 14, { size: 40, font: FONT.hand, nib: false });
  }
  load(F2 - 300, UB + 2, 150, 'P', { u: L.p4 ?? 0, lx: -50 });
  if ((L.two ?? 0) > 0) {
    const k = eo(L.two), yN = UB + BH + 46;
    line([[RA, yN + 230], [RA, lerp(yN + 230, yN + 2, k)]], { w: LW.out * 1.6, nib: false });
    if (L.two > .6) { arrow([RA, yN + 2], [0, 1], 0, 40, 15); text('2P', RA - 140, yN + 150, { size: 74, font: FONT.hand, u: seg(L.two, .6, 1), nib: false }); }
  }
  if (o.hookQ > 0) {   // hook: an unexplained load readout
    const yN = UB + BH + 46 + sag * 46;
    line([[RA, yN + 170], [RA, yN + 4]], { w: LW.out, nib: false, v: o.hookQ });
    arrow([RA, yN + 4], [0, 1], 0, 30, 11);
    text('LOAD = ?', RA + 30, yN + 150, { size: 40, font: FONT.hand, nib: false, v: o.hookQ });
  }
}
function stampFx(x, y, s, a, word) {
  if (a <= 0) return;
  f.globalCompositeOperation = 'lighter';
  camMatrix(f, x, y, -.14); f.scale(s, s);
  f.strokeStyle = `rgba(0,0,255,${a})`; f.lineWidth = 9; f.strokeRect(-230, -62, 460, 124);
  f.lineWidth = 3; f.strokeRect(-216, -49, 432, 98);
  f.fillStyle = `rgba(0,0,255,${a})`; f.font = `700 78px ${FONT.tech}`; f.textAlign = 'center'; f.textBaseline = 'middle'; f.letterSpacing = '10px';
  f.fillText(word, 6, 4); f.letterSpacing = '0px'; f.setTransform(1, 0, 0, 1, 0, 0);
}
// ——— subtitles: drawing-note boxes on the overlay, placed per shot ———
export let LINES = [], DURS = {};
export function setLines(l, d) { LINES = l; DURS = d; }
const ORDER = ['v1', 'v2', 'v3', 'v4', 'v5', 'v5b', 'v6', 'v7', 'v8'];
const CUTS = [T.s1, T.s2, T.s3, T.s4, T.s5, T.s6, T.s7];
export function subs() {
  return ORDER.map((id, i) => {
    const t0 = VO[id], L = LINES.find(l => l.id === id); let t1 = Math.max(t0 + DURS[id] + .6, t0 + 1.8);
    const nx = ORDER[i + 1]; if (nx) t1 = Math.min(t1, VO[nx] - .1); else t1 = Math.min(t1, T.end - .3);
    return { id, n: i + 1, t0, t1, text: L ? (L.sub || L.text) : '' };
  });
}
const SUBY = { v1: 200, v2: 1300, v3: 1320, v4: 150, v5: 150, v5b: 150, v6: 150, v7: 1240, v8: 300 };
function wrap(str, size, maxW) {
  const c = ov; c.font = `400 ${size}px Architects`; const words = str.split(' '), out = []; let cur = '';
  for (const w of words) { const tt = cur ? cur + ' ' + w : w; if (c.measureText(tt).width > maxW && cur) { out.push(cur); cur = w; } else cur = tt; }
  if (cur) out.push(cur); return out;
}
function subtitle(n, str, u, a, y0) {
  if (a <= 0) return;
  const c = ov; c.setTransform(1, 0, 0, 1, 0, 0);
  const SZ = 44; const ls = wrap(str, SZ, 760); c.font = `400 ${SZ}px Architects`;
  const tw = Math.max(...ls.map(l => c.measureText(l).width));
  const w = 124 + tw + 40, h = 62 + ls.length * 54, x0 = Math.round((W - w) / 2);
  c.globalAlpha = a;
  c.fillStyle = 'rgba(12,28,62,.72)'; c.fillRect(x0, y0, w, h);
  c.strokeStyle = 'rgba(232,240,250,.92)'; c.lineWidth = 1.6; c.strokeRect(x0 + .5, y0 + .5, w, h);
  c.lineWidth = 1; c.strokeRect(x0 + 6.5, y0 + 6.5, w - 12, h - 12);
  c.beginPath(); c.moveTo(x0 + 108, y0 + 16); c.lineTo(x0 + 108, y0 + h - 16); c.stroke();
  c.fillStyle = 'rgba(234,241,250,1)'; c.textAlign = 'center'; c.textBaseline = 'middle';
  c.font = `700 18px B612`; c.letterSpacing = '3px'; c.fillText('NOTE', x0 + 56, y0 + 30);
  c.font = `700 34px B612`; c.letterSpacing = '0px'; c.fillText(String(n), x0 + 55, y0 + 64);
  c.textAlign = 'left'; c.font = `400 ${SZ}px Architects`;
  const total = ls.reduce((s, l) => s + l.length, 0); let acc = 0;
  ls.forEach((l, i) => { const uu = clamp((u * total - acc) / l.length); acc += l.length; if (uu <= 0) return; const lw2 = c.measureText(l).width; c.save(); c.beginPath(); c.rect(x0 + 116, y0, (lw2 + 16) * uu, h); c.clip(); c.fillText(l, x0 + 126, y0 + 33 + 27 + i * 54 - 2); c.restore(); });
  c.globalAlpha = 1; c.textBaseline = 'alphabetic';
}
// ——— sound / cue events ———
export const EV = [];
const ev = (t, type, o = {}) => EV.push({ t: +t.toFixed(3), type, ...o });
const PEN = [   // [start, end] of each drawing stroke group (pen scratch)
  [5.1, 5.7], [5.8, 6.4], [6.6, 7.3], [7.6, 8.5], [9.3, 10.2], [11.6, 12.3], [12.4, 13.2], [13.3, 14.0], [14.0, 14.6], [14.7, 15.3],
  [16.3, 17.0], [17.0, 17.6], [17.6, 18.2], [18.2, 18.6], [19.4, 20.0], [20.0, 20.6],
  [22.6, 23.0], [23.1, 23.5], [24.6, 25.3], [25.3, 25.9], [25.9, 26.5], [26.5, 27.0], [27.0, 27.6],
  [32.0, 32.5], [33.6, 34.1], [34.4, 35.0],
  [46.4, 47.0], [48.6, 49.0], [49.1, 50.3]];
PEN.forEach(([a, b]) => ev(a, 'pen', { d: +(b - a).toFixed(3) }));
for (let k = 0; k < 9; k++) ev(.3 + k * .5 + (k > 5 ? (k - 5) * -.07 : 0), 'creak', { a: .35 + k * .07 });
ev(4.55, 'creak', { a: 1 }); ev(T.s1, 'slap');
ev(22.62, 'erase'); ev(23.45, 'whoosh'); ev(STAMP_T, 'stamp');
ev(31.8, 'whoosh'); ev(33.6, 'tick'); ev(34.4, 'thump');
for (let k = 0; k < 8; k++) ev(T.s5 + .2 + k * .3, 'creak', { a: .5 + k * .07 });
ev(FAIL_T, 'pop'); ev(FAIL_T + .08, 'whoosh'); ev(DROP_T + .5, 'thud', { a: .7 }); ev(DROP_T + .62, 'crash'); ev(DROP_T + .7, 'rumble');
ev(T.s7 + .1, 'whoosh'); ev(53.0, 'cap');
ORDER.forEach(id => ev(VO[id], 'vo', { id }));
// ——— the frame ———
export function renderFilm(t) {
  const c = camAt(t); setCam({ x: c.x, y: c.y, z: c.z, r: 0 }); clear();
  border(); header();
  const o = { sheet: [SW, SH], cam: { ...c }, seed: 7 };
  // titles + notes (fixed furniture)
  const rev = t >= 27.0 ? seg(t, 27.0, 27.6) : 0;
  const status = t >= T.s7 ? seg(t, 48.6, 50.3) : 0;
  if (t >= T.s1) { titleBlock({ rev: t < T.s1 + .01 ? 0 : rev, status }); notes(t); }
  if (t < T.s1) {   // HOOK: flash-forward on FIG. 2, the nut straining
    const sag = .55 * eio(seg(t, .2, 4.6));
    fig2(t, { sag, hookQ: seg(t, 1.0, 2.0), u: { lab: 0, fig: 0 } });
    fig1(t, {});
  } else {
    // FIG. A
    const A = t < T.s6 ? {
      floor: seg(t, 5.1, 5.7), walls: seg(t, 5.8, 6.4), crowd: seg(t, 7.6, 8.5), roof: seg(t, 11.6, 12.3), rods: seg(t, 12.4, 13.2),
      l4: seg(t, 13.3, 14.0), l2: seg(t, 14.0, 14.6), lab: seg(t, 14.7, 15.3), fig: seg(t, 9.3, 10.2) } : {};
    let d4 = 0, d2 = 0, kink = 0, fail = t >= DROP_T;
    if (fail) {   // free fall: L4 drops onto L2, then both to the floor
      const tau = t - DROP_T, G = 2630, t1 = Math.sqrt(2 * 370 / G);
      d4 = Math.min(.5 * G * tau * tau, 370);
      if (tau > t1) { const k = tau - t1; d2 = Math.min(.5 * G * .55 * k * k + 680 * .45 * k, 330); d4 = 370 + d2 * .98; }
      kink = 46 * clamp((tau - .6) / .2);
    }
    elevation(t, { u: A, d4, d2, kink, fail });
    if (fail) {   // dust settling: fine hatching that thins out
      const k = t - DROP_T - .55;
      if (k > 0) { const a = Math.max(0, .75 - k * .16), hgt = 60 + 160 * eo(k / 1.5); if (a > .03) hatch(rect(XL + 20, FLOOR - hgt - 60, XR - 20, FLOOR), { sp: 7 + k * 6, v: a, ang: -Math.PI / 4 }); }
    }
    // FIG. 1
    if (t >= T.s2) fig1(t, { u: { beams: seg(t, 16.3, 17.6), rod: seg(t, 17.6, 18.2), nuts: seg(t, 18.2, 18.6), p: seg(t, 19.2, 19.9), lab: seg(t, 19.4, 20.0), fig: seg(t, 20.0, 20.6) }, strike: seg(t, 22.6, 23.5) });
    // FIG. 2
    if (t >= T.s3) {
      const failNow = t >= FAIL_T;
      const sag = t >= T.s5 ? (failNow ? 1 : lerp(.55, 1, eio(seg(t, T.s5, 41.0)))) : 0;
      const tear = failNow ? eo(seg(t, FAIL_T, FAIL_T + .12)) : 0;
      const bdy = failNow ? .5 * 2630 * Math.pow(t - FAIL_T, 2) : 0;
      const L = t >= T.s4 && t < T.s5 ? { p2: seg(t, 31.8, 32.4), flow: seg(t, 32.3, 33.0), p4: seg(t, 33.6, 34.1), two: seg(t, 34.4, 35.0) } : {};
      fig2(t, { u: { beams: seg(t, 24.6, 25.9), rodA: seg(t, 25.9, 26.3), rodB: seg(t, 26.3, 26.8), nuts: seg(t, 26.8, 27.2), lab: seg(t, 27.0, 27.6), fig: seg(t, 25.3, 25.9) }, sag, tear, bdy, L });
      if (t >= STAMP_T) stampFx(1400, 2846, .74, clamp((t - STAMP_T) / .05), 'APPROVED');
    }
  }
  nibs();
  // subtitles
  for (const s of subs()) {
    if (t < s.t0 || t > s.t1 + .25) continue;
    const a = clamp((s.t1 + .25 - t) / .25) * clamp((t - s.t0) / .08);
    subtitle(s.n, s.text, clamp((t - s.t0) / .35), a, SUBY[s.id]);
  }
  return o;
}
