// Rook Studio — shared helpers (plain script, globals on purpose: loaded via file://)
const C = {
  teal: '#2F6F73', tealD: '#234F52', tealL: '#7FB3AE', tealXL: '#BFDCD3', tealW: '#3B7C80',
  orange: '#D9692E', orangeD: '#B4521F', mustard: '#E2B33C', mustardD: '#C4952A', mustardL: '#F0CC6A',
  cream: '#F3E9D2', creamD: '#E4D6B6', ink: '#1C1B1A', ink2: '#2A2827', pink: '#E3A6A0', pinkD: '#C9837D',
  wood: '#B9783F', woodD: '#8E5A2C', brass: '#C99A2E', amber: '#E9A93A', beak: '#3A3836', beakL: '#5E5A55',
  white: '#FBF6EA', sheen: '#4A8A8E', mouth: '#5A1F1F',
};

let _uid = 0;
const uid = (p = 'c') => p + (_uid++);
const resetUid = () => { _uid = 0; };

const clamp = (x, a = 0, b = 1) => Math.max(a, Math.min(b, x));
const lerp = (a, b, t) => a + (b - a) * t;
const ease = t => { t = clamp(t); return t < .5 ? 2 * t * t : 1 - Math.pow(-2 * t + 2, 2) / 2; };
const easeOut = t => 1 - Math.pow(1 - clamp(t), 3);
const easeBack = t => { t = clamp(t); const c1 = 1.70158, c3 = c1 + 1; return 1 + c3 * Math.pow(t - 1, 3) + c1 * Math.pow(t - 1, 2); };
const rnd = seed => { let s = seed * 9301 + 49297; return () => { s = (s * 9301 + 49297) % 233280; return s / 233280; }; };
const hashStr = s => { let h = 0; for (const ch of String(s)) h = (h * 31 + ch.charCodeAt(0)) | 0; return Math.abs(h); };

const g = (attrs, inner) => `<g ${attrs}>${inner}</g>`;
const tr = (x, y, inner, extra = '') => `<g transform="translate(${x.toFixed ? x.toFixed(2) : x},${y.toFixed ? y.toFixed(2) : y}) ${extra}">${inner}</g>`;
const esc = s => String(s).replace(/&/g, '&amp;').replace(/</g, '&lt;').replace(/>/g, '&gt;');

// Keyframed value: either a plain value or [[time, value], ...]
function kf(v, t) {
  if (!Array.isArray(v) || !Array.isArray(v[0])) return { cur: v, prev: v, since: 1e9 };
  let cur = v[0][1], prev = v[0][1], since = t - v[0][0];
  for (let i = 0; i < v.length; i++) {
    if (t >= v[i][0]) { prev = i > 0 ? v[i - 1][1] : v[i][1]; cur = v[i][1]; since = t - v[i][0]; }
  }
  return { cur, prev, since };
}
// Numeric keyframes with easing between them: [[t, n], ...]
function kfNum(v, t) {
  if (!Array.isArray(v)) return v;
  if (t <= v[0][0]) return v[0][1];
  for (let i = 0; i < v.length - 1; i++) {
    const [t0, a] = v[i], [t1, b] = v[i + 1];
    if (t <= t1) return lerp(a, b, ease((t - t0) / (t1 - t0)));
  }
  return v[v.length - 1][1];
}

function blinkAt(t, seed) {
  const r = rnd(seed)(); const period = 2.8 + r * 2.2; const ph = (t + r * 7) % period;
  if (ph < .07) return ph / .07; if (ph < .16) return 1 - (ph - .07) / .09; return 0;
}

// Text helper (SVG text), centred by default
function text(x, y, str, o = {}) {
  const a = [`x="${x}"`, `y="${y}"`, `font-family="${o.font || 'Inter'}"`, `font-weight="${o.weight || 800}"`,
    `font-size="${o.size || 40}"`, `text-anchor="${o.anchor || 'middle'}"`, `fill="${o.fill || 'currentColor'}"`];
  if (o.ls) a.push(`letter-spacing="${o.ls}"`);
  if (o.stroke) a.push(`stroke="${o.stroke}" stroke-width="${o.sw || 8}" paint-order="stroke" stroke-linejoin="round"`);
  if (o.style) a.push(`font-style="${o.style}"`);
  if (o.opacity != null) a.push(`opacity="${o.opacity}"`);
  return `<text ${a.join(' ')}>${esc(str)}</text>`;
}
