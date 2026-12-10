// Rook Studio — character rigs. Origin = feet centre; +x = the way the character faces.
// State: { t, mouth 0..1, blink 0..1, talking, pose, posePrev, poseSince, expr, look:[x,y], hold, glasses }

// ------------------------------------------------------------------ poses
// Arm angles in degrees "forward" from hanging straight down: [upper, lower].
const POSES = {
  rook: {
    rest: { f: [8, 6], b: [6, 4] },
    hold: { f: [30, 105], b: [8, 10] },
    cup: { f: [28, 118], b: [8, 10] },
    point: { f: [95, 8], b: [8, 8] },
    gesture: { f: [40, 92], b: [10, 12] },
    explain: { f: [45, 75], b: [35, 70] },
    shrug: { f: [50, 60], b: [50, 60] },
    reach: { f: [75, 25], b: [8, 8] },
    chin: { f: [35, 140], b: [12, 60] },
  },
  pig: {
    rest: { f: [12], b: [10] },
    hold: { f: [75], b: [60] },
    point: { f: [100], b: [15] },
    wave: { f: [160], b: [15] },
    up: { f: [150], b: [150] },
    frantic: { f: [130], b: [120] },
    hips: { f: [-25], b: [-25] },
    sleepy: { f: [55], b: [12] },
  },
  goose: { rest: {} },
};

function armAngles(kind, st) {
  const P = POSES[kind];
  const a = P[st.pose] || P.rest, b = P[st.posePrev] || a;
  const k = ease((st.poseSince ?? 9) / 0.3);
  const mix = (x, y) => x.map((v, i) => lerp(y[i], v, k));
  let f = mix(a.f, b.f), bk = mix(a.b, b.b);
  if (st.pose === 'frantic') { f = f.map(v => v + Math.sin(st.t * 14) * 18); bk = bk.map(v => v + Math.cos(st.t * 13) * 18); }
  if (st.talking && st.pose !== 'hold' && st.pose !== 'cup') { const w = Math.sin(st.t * 5.3) * 5 * (st.mouth || 0); f = f.map(v => v + w); }
  return { f, b: bk };
}

// ------------------------------------------------------------------ eyes
function amberEye(cx, cy, r, lid, look, lidCol, lower = 0) {
  const id = uid('e');
  const px = cx + (look[0] || 0) * r * .32, py = cy + (look[1] || 0) * r * .28;
  return `<clipPath id="${id}"><circle cx="${cx}" cy="${cy}" r="${r}"/></clipPath>
  <circle cx="${cx}" cy="${cy}" r="${r}" fill="${C.amber}"/>
  <circle cx="${cx}" cy="${cy}" r="${r * .72}" fill="none" stroke="#C47E1E" stroke-width="${r * .12}" opacity=".6"/>
  <circle cx="${px}" cy="${py}" r="${r * .46}" fill="${C.ink}"/>
  <circle cx="${px - r * .2}" cy="${py - r * .22}" r="${r * .16}" fill="${C.white}"/>
  <g clip-path="url(#${id})"><rect x="${cx - r - 2}" y="${cy - r - 2}" width="${2 * r + 4}" height="${(2 * r + 2) * clamp(lid) + 1}" fill="${lidCol}"/>
  ${lower > 0 ? `<rect x="${cx - r - 2}" y="${cy + r - (2 * r) * lower}" width="${2 * r + 4}" height="${2 * r * lower + 2}" fill="${lidCol}"/>` : ''}</g>`;
}

// ------------------------------------------------------------------ ROOK (raven)
const ROOK_EXPR = {
  neutral: { lid: [.28, .28], brow: [0, 0], by: 0, tilt: 0 },
  amused: { lid: [.32, .3], brow: [-4, 6], by: 0, tilt: 3, lower: .12 },
  curious: { lid: [.08, .08], brow: [-10, -10], by: -7, tilt: 7 },
  skeptical: { lid: [.12, .4], brow: [-14, 10], by: -4, tilt: -3 },
  serious: { lid: [.36, .36], brow: [12, -12], by: 3, tilt: 0 },
  surprised: { lid: [0, 0], brow: [-6, -6], by: -12, tilt: 0 },
  warm: { lid: [.36, .36], brow: [-6, 6], by: -2, tilt: 5, lower: .2 },
};

function sleeve(len, w, col, colD) {
  return `<rect x="${-w / 2}" y="-6" width="${w}" height="${len + 10}" rx="${w / 2}" fill="${col}"/>
  <rect x="${-w / 2}" y="${len - 14}" width="${w}" height="16" rx="6" fill="${colD}"/>`;
}
function featherHand() {
  return `<path d="M-16,-2 L-22,34 L-11,26 L-5,46 L3,30 L13,42 L17,-2 Z" fill="${C.ink}"/>
  <path d="M-16,-2 L-22,34 L-11,26" fill="none" stroke="${C.sheen}" stroke-width="2.5" opacity=".7"/>`;
}

function heldItem(kind, total, t) {
  const up = `rotate(${total})`; // counter-rotate so items stay upright
  if (!kind) return '';
  if (kind === 'card') return `<g transform="translate(0,40) ${up}"><g transform="translate(-10,-70) rotate(-8)">
    <rect x="-70" y="-46" width="140" height="92" rx="6" fill="${C.cream}" stroke="${C.creamD}" stroke-width="3"/>
    <rect x="-70" y="-46" width="140" height="16" rx="6" fill="${C.orange}"/>
    ${[0, 1, 2].map(i => `<rect x="-55" y="${-14 + i * 18}" width="${[100, 80, 92][i]}" height="5" rx="2" fill="${C.tealL}"/>`).join('')}</g></g>`;
  if (kind === 'cup') return `<g transform="translate(0,26) ${up}"><g transform="translate(-6,-30)">
    <path d="M-34,-28 L34,-28 L26,22 Q0,32 -26,22 Z" fill="${C.cream}"/><rect x="-34" y="-18" width="68" height="9" fill="${C.teal}"/>
    <path d="M32,-18 q26,4 4,26" fill="none" stroke="${C.cream}" stroke-width="8"/>
    ${[0, 1].map(i => `<path d="M${-10 + i * 18},-36 q-10,-${18 + 6 * Math.sin(t * 3 + i)} 0,-${38 + 4 * Math.sin(t * 2 + i)}" fill="none" stroke="${C.white}" stroke-width="4" opacity=".5" stroke-linecap="round"/>`).join('')}</g></g>`;
  if (kind === 'page') return `<g transform="translate(0,40) ${up}"><g transform="translate(0,-80) rotate(-6)">
    <rect x="-62" y="-84" width="124" height="168" fill="${C.cream}" stroke="${C.creamD}" stroke-width="3"/>
    ${text(0, -52, 'GOOD HEALTH', { size: 18, weight: 900, fill: C.teal })}
    ${[0, 1, 2, 3, 4, 5].map(i => `<rect x="-48" y="${-30 + i * 18}" width="${i === 3 ? 60 : 96}" height="6" rx="2" fill="${i === 2 ? C.orange : C.tealL}"/>`).join('')}</g></g>`;
  return '';
}

function rook(st) {
  const t = st.t, m = st.mouth || 0;
  const E = ROOK_EXPR[st.expr] || ROOK_EXPR.neutral;
  const breathe = Math.sin(t * 2.1) * 2.5;
  const nod = st.talking ? Math.sin(t * 7.5) * 2.2 * m : 0;
  const tilt = E.tilt + nod + Math.sin(t * .9) * 1.2;
  const A = armAngles('rook', st);
  const blink = st.blink || 0;
  const lidL = clamp(E.lid[0] + blink), lidR = clamp(E.lid[1] + blink);
  const look = st.look || [.5, 0];
  const gl = st.glassesK ?? 0; // 0 = on head, 1 = on eyes

  const arm = (side) => {
    const [a1, a2] = side === 'f' ? A.f : A.b;
    const x = side === 'f' ? 64 : -58, dark = side === 'b';
    const col = dark ? C.mustardD : C.mustard, colD = dark ? '#A87E22' : C.mustardD;
    const held = side === 'f' ? heldItem(st.hold, a1 + a2, t) : '';
    return `<g transform="translate(${x},${-322 + breathe}) rotate(${-a1})">${sleeve(112, 44, col, colD)}
      <g transform="translate(0,112) rotate(${-a2})">${sleeve(96, 38, col, colD)}<g transform="translate(0,100)">${featherHand()}${held}</g></g></g>`;
  };

  const torso = `<g transform="translate(0,${breathe * .4})">
    <path d="M-58,-112 L-150,-40 L-120,-36 L-150,-8 L-60,-70 Z" fill="${C.ink}"/>
    <path d="M-80,-335 Q-104,-330 -106,-298 L-100,-112 Q-98,-92 -78,-90 L78,-90 Q98,-92 100,-112 L106,-298 Q104,-330 80,-335 Z" fill="${C.mustard}"/>
    <path d="M-100,-128 L100,-128 L100,-112 Q98,-92 78,-90 L-78,-90 Q-98,-92 -100,-112 Z" fill="${C.mustardD}"/>
    ${[-80, -60, -40, -20, 0, 20, 40, 60, 80].map(x => `<line x1="${x}" y1="-126" x2="${x}" y2="-94" stroke="#B08523" stroke-width="3"/>`).join('')}
    <path d="M-34,-336 L0,-232 L34,-336 Z" fill="${C.cream}"/>
    <path d="M-34,-336 L-12,-300 L-2,-336 Z M34,-336 L12,-300 L2,-336 Z" fill="${C.white}"/>
    <path d="M-9,-322 L9,-322 L12,-256 L0,-238 L-12,-256 Z" fill="${C.teal}"/><rect x="-10" y="-330" width="20" height="14" rx="4" fill="${C.tealD}"/>
    <path d="M-34,-336 L0,-232 L0,-92" fill="none" stroke="${C.mustardD}" stroke-width="5"/>
    <path d="M34,-336 L0,-232" fill="none" stroke="${C.mustardD}" stroke-width="5"/>
    ${[-205, -168, -131].map(y => `<circle cx="7" cy="${y}" r="6" fill="#8A5A1E"/>`).join('')}
    <path d="M38,-176 L82,-176 L80,-140 L40,-140 Z" fill="${C.mustardD}" opacity=".55"/>
  </g>`;

  const legs = `<g stroke="${C.ink}" stroke-width="12" stroke-linecap="round" fill="none">
    <path d="M-26,-92 L-28,-6 M26,-92 L30,-6"/>
    <path d="M-28,-6 l-24,6 M-28,-6 l4,8 M-28,-6 l22,6 M30,-6 l-20,6 M30,-6 l6,8 M30,-6 l26,6" stroke-width="8"/></g>`;

  // head
  const gy = lerp(-520, -455, gl), gx = lerp(0, 32, gl);
  const glasses = `<g transform="translate(${gx},${gy})" opacity="${gl > .01 && gl < .99 ? 1 : 1}">
    <circle cx="-26" cy="0" r="${lerp(19, 27, gl)}" fill="${C.white}" fill-opacity=".18" stroke="${C.brass}" stroke-width="6"/>
    <circle cx="28" cy="0" r="${lerp(19, 23, gl)}" fill="${C.white}" fill-opacity=".18" stroke="${C.brass}" stroke-width="6"/>
    <path d="M-7,0 q10,-8 16,0" fill="none" stroke="${C.brass}" stroke-width="5"/>
    <path d="M-45,-4 L-84,${lerp(10, 0, gl)}" stroke="${C.brass}" stroke-width="5"/></g>`;
  const ma = m * 17;
  const head = `<g transform="rotate(${tilt},0,-340)">
    <path d="M-44,-372 L-34,-330 L-18,-352 L-8,-322 L4,-350 L16,-322 L28,-352 L40,-330 L50,-372 Z" fill="${C.ink}"/>
    <ellipse cx="0" cy="-442" rx="94" ry="100" fill="${C.ink}"/>
    <path d="M-80,-470 Q-60,-532 6,-540" fill="none" stroke="${C.sheen}" stroke-width="10" stroke-linecap="round" opacity=".55"/>
    <path d="M-86,-430 Q-86,-470 -70,-492" fill="none" stroke="${C.sheen}" stroke-width="6" stroke-linecap="round" opacity=".35"/>
    <path d="M-10,-536 Q-26,-586 -4,-600 Q2,-570 14,-538 Z" fill="${C.white}"/>
    <path d="M6,-538 Q10,-574 30,-584 Q22,-556 20,-536 Z" fill="${C.white}" opacity=".85"/>
    ${gl < .5 ? glasses : ''}
    <g transform="translate(0,${E.by})">
      <path d="M${8 - 22},${-486} l44,${E.brow[0] * .6}" stroke="${C.sheen}" stroke-width="8" stroke-linecap="round"/>
      <path d="M${56},${-484} l34,${-E.brow[1] * .5}" stroke="${C.sheen}" stroke-width="7" stroke-linecap="round"/>
    </g>
    ${amberEye(10, -452, 25, lidL, look, C.ink2, E.lower || 0)}
    ${amberEye(70, -450, 20, lidR, look, C.ink2, E.lower || 0)}
    <g transform="rotate(${ma},70,-418)"><path d="M70,-428 L150,-412 L176,-404 Q130,-392 74,-400 Z" fill="${C.mouth}"/>
      <path d="M68,-420 Q140,-414 174,-408 Q128,-388 70,-398 Z" fill="${C.beak}"/></g>
    <path d="M62,-462 Q150,-470 204,-420 Q160,-412 66,-418 Z" fill="${C.beak}"/>
    <path d="M90,-456 Q150,-460 190,-428" fill="none" stroke="${C.beakL}" stroke-width="5" stroke-linecap="round"/>
    <ellipse cx="104" cy="-446" rx="7" ry="4" fill="${C.ink}"/>
    ${gl >= .5 ? glasses : ''}
  </g>`;

  return `${arm('b')}${legs}${torso}${head}${arm('f')}`;
}

// ------------------------------------------------------------------ BUNSENS (guinea pigs)
const PIGS = {
  pip: { fur: '#D9692E', furD: '#B4521F', blaze: C.white, outfit: 'stripes', scale: .82, tuft: true },
  marla: { fur: '#C9955A', furD: '#A97A45', blaze: C.cream, outfit: 'dots', scale: 1.0, bow: true, beads: true },
  gus: { fur: '#7A4E2D', furD: '#5E3A20', blaze: '#E8D3B0', outfit: 'shirt', scale: 1.06, stache: true },
};
const PIG_EXPR = {
  neutral: { lid: 0, brow: [0, 0], by: 0 },
  happy: { lid: 0, brow: [-4, -4], by: -4, smile: 1 },
  frantic: { lid: 0, brow: [-14, 14], by: -10, wide: 1.25 },
  sleepy: { lid: .55, brow: [4, -4], by: 4 },
  curious: { lid: 0, brow: [-8, -2], by: -8, wide: 1.1 },
  confused: { lid: .15, brow: [-12, 8], by: -2 },
  smug: { lid: .35, brow: [6, -6], by: 0, smile: 1 },
  surprised: { lid: 0, brow: [-6, -6], by: -14, wide: 1.3 },
  sheepish: { lid: .3, brow: [8, -8], by: 2 },
};

function pig(st, who) {
  const P = PIGS[who], t = st.t, m = st.mouth || 0;
  const E = PIG_EXPR[st.expr] || PIG_EXPR.neutral;
  const breathe = Math.sin(t * 2.4 + who.length) * 3;
  const bounce = st.talking ? Math.abs(Math.sin(t * 8)) * 5 * m : 0;
  const A = armAngles('pig', st);
  const bid = uid('b');
  const wide = E.wide || 1;
  const blink = clamp(E.lid + (st.blink || 0));
  const look = st.look || [.4, 0];

  let outfit = '';
  if (P.outfit === 'stripes') outfit = [0, 1, 2, 3, 4, 5, 6, 7].map(i => `<rect x="-140" y="${-232 + i * 30}" width="280" height="15" fill="${C.teal}"/>`).join('') ;
  if (P.outfit === 'dots') { let d = ''; for (let y = -220; y < 0; y += 34) for (let x = -130; x < 140; x += 34) d += `<circle cx="${x + ((y / 34) % 2 ? 17 : 0)}" cy="${y}" r="7" fill="${C.cream}"/>`; outfit = d; }
  if (P.outfit === 'shirt') outfit = `<path d="M-14,-232 L14,-232 L18,-120 L0,-100 L-18,-120 Z" fill="${C.orange}"/><path d="M-50,-236 L0,-210 L50,-236 L30,-190 L0,-205 L-30,-190 Z" fill="${C.cream}"/>`;
  const outfitBase = { stripes: C.cream, dots: C.pink, shirt: C.white }[P.outfit];

  const arm = side => {
    const a = side === 'f' ? A.f[0] : A.b[0], x = side === 'f' ? 92 : -88;
    return `<g transform="translate(${x},${-205 + breathe}) rotate(${-a})">
      <rect x="-20" y="-10" width="40" height="92" rx="20" fill="${side === 'f' ? P.fur : P.furD}"/>
      <ellipse cx="0" cy="82" rx="18" ry="14" fill="${C.pink}"/></g>`;
  };

  const ex = 22; // features shifted toward facing side
  const eye = (x, y) => {
    const ry = 15 * wide * (1 - blink * .92);
    return `<ellipse cx="${x}" cy="${y}" rx="${11 * wide}" ry="${Math.max(1.5, ry)}" fill="${C.ink}"/>
      ${blink < .5 ? `<circle cx="${x - 3 + look[0] * 2}" cy="${y - 5}" r="4" fill="${C.white}"/>` : ''}`;
  };
  const mouthOpen = m > .05 ? `<ellipse cx="${ex + 4}" cy="-262" rx="${9 + m * 5}" ry="${3 + m * 13}" fill="${C.mouth}"/>` :
    (E.smile ? `<path d="M${ex - 14},-266 q9,10 18,0 q9,10 18,0" fill="none" stroke="${C.ink}" stroke-width="3.5" stroke-linecap="round"/>` :
      `<path d="M${ex - 10},-264 q7,6 14,0 q7,6 14,0" fill="none" stroke="${C.ink}" stroke-width="3.5" stroke-linecap="round"/>`);

  const head = `<g transform="translate(0,${-bounce})">
    <g transform="translate(-74,-356) rotate(-28)"><ellipse rx="34" ry="24" fill="${P.furD}"/><ellipse cx="2" cy="4" rx="22" ry="13" fill="${C.pink}"/></g>
    <g transform="translate(80,-356) rotate(28)"><ellipse rx="34" ry="24" fill="${P.furD}"/><ellipse cx="-2" cy="4" rx="22" ry="13" fill="${C.pink}"/></g>
    <ellipse cx="4" cy="-298" rx="104" ry="86" fill="${P.fur}"/>
    <ellipse cx="${ex + 2}" cy="-286" rx="44" ry="66" fill="${P.blaze}"/>
    ${P.tuft ? `<path d="M-6,-380 q10,-40 30,-34 q-14,10 -6,30 Z" fill="${P.fur}"/>` : ''}
    ${P.bow ? `<g transform="translate(-50,-370) rotate(-15)"><path d="M0,0 l-34,-18 l0,36 Z M0,0 l34,-18 l0,36 Z" fill="${C.pink}"/><circle r="10" fill="${C.pinkD}"/></g>` : ''}
    <g transform="translate(0,${E.by})">
      <path d="M${ex - 46},-338 l26,${E.brow[0] * .5}" stroke="${P.furD}" stroke-width="7" stroke-linecap="round"/>
      <path d="M${ex + 22},-338 l26,${-E.brow[1] * .5}" stroke="${P.furD}" stroke-width="7" stroke-linecap="round"/></g>
    ${eye(ex - 32, -312)}${eye(ex + 38, -312)}
    <ellipse cx="${ex - 52}" cy="-278" rx="16" ry="10" fill="${C.pink}" opacity=".55"/>
    <ellipse cx="${ex + 60}" cy="-278" rx="16" ry="10" fill="${C.pink}" opacity=".55"/>
    <path d="M${ex - 6},-290 q10,-8 20,0 q-10,12 -20,0 Z" fill="${C.pinkD}"/>
    ${P.stache ? `<path d="M${ex - 30},-276 q16,-14 34,-4 q18,-10 34,4 q-18,10 -34,0 q-16,10 -34,0 Z" fill="${C.ink}"/>` : ''}
    ${mouthOpen}
    <g stroke="${C.ink}" stroke-width="2" opacity=".5"><path d="M${ex - 20},-282 l-40,-6 M${ex - 20},-278 l-40,6 M${ex + 30},-282 l40,-6 M${ex + 30},-278 l40,6"/></g>
  </g>`;

  const body = `<clipPath id="${bid}"><ellipse cx="0" cy="-130" rx="112" ry="130"/></clipPath>
    <ellipse cx="0" cy="-130" rx="112" ry="130" fill="${P.fur}"/>
    <g clip-path="url(#${bid})"><rect x="-140" y="-236" width="280" height="240" fill="${outfitBase}"/>${outfit}</g>
    ${P.beads ? [-60, -40, -20, 0, 20, 40, 60].map((x, i) => `<circle cx="${x}" cy="${-222 + Math.abs(x) * .25}" r="7" fill="${C.cream}"/>`).join('') : ''}
    <ellipse cx="-46" cy="-4" rx="30" ry="12" fill="${C.pink}"/><ellipse cx="50" cy="-4" rx="30" ry="12" fill="${C.pink}"/>`;

  return `<g transform="scale(${P.scale}) translate(0,${breathe * .3})">${arm('b')}${body}${head}${arm('f')}</g>`;
}

// ------------------------------------------------------------------ MADAME HONK (goose) — origin at base of neck
function honk(st) {
  const t = st.t, m = st.mouth || 0;
  const sway = Math.sin(t * 1.6) * 4 + (st.talking ? Math.sin(t * 9) * 4 * m : 0);
  const blink = clamp((st.blink || 0) + (st.expr === 'smug' ? .4 : 0));
  const hx = 50 + sway, hy = -300;
  return `<ellipse cx="-20" cy="70" rx="170" ry="110" fill="${C.white}" stroke="${C.ink}" stroke-width="4"/>
    <path d="M0,20 C-10,-120 ${hx - 70},-170 ${hx - 10},${hy + 30}" fill="none" stroke="${C.ink}" stroke-width="78" stroke-linecap="round"/>
    <path d="M0,20 C-10,-120 ${hx - 70},-170 ${hx - 10},${hy + 30}" fill="none" stroke="${C.white}" stroke-width="70" stroke-linecap="round"/>
    ${[-40, -20, 0, 20, 40].map((x, i) => `<circle cx="${x + 2}" cy="${-14 + Math.abs(x) * .2}" r="9" fill="${C.cream}" stroke="${C.creamD}" stroke-width="2"/>`).join('')}
    <g transform="translate(${hx},${hy}) rotate(${sway * .6})">
      <ellipse cx="0" cy="0" rx="72" ry="60" fill="${C.white}" stroke="${C.ink}" stroke-width="4"/>
      <g transform="rotate(${m * 20},58,14)"><path d="M58,10 L128,22 L60,34 Z" fill="${C.orangeD}"/></g>
      <path d="M56,-10 Q110,-6 140,16 Q100,22 58,18 Z" fill="${C.orange}"/>
      <circle cx="22" cy="-16" r="11" fill="${C.ink}"/><circle cx="19" cy="-20" r="3.5" fill="${C.white}"/>
      ${blink > .05 ? `<rect x="9" y="-29" width="26" height="${24 * blink}" fill="${C.white}"/>` : ''}
      <path d="M2,-34 l34,-8" stroke="${C.ink}" stroke-width="5" stroke-linecap="round"/>
      <g transform="translate(-10,-62) rotate(-10)">
        <ellipse cx="0" cy="8" rx="64" ry="12" fill="${C.pinkD}"/><rect x="-44" y="-30" width="88" height="40" rx="10" fill="${C.pink}"/>
        <circle cx="40" cy="-14" r="15" fill="${C.mustard}"/><circle cx="40" cy="-14" r="6" fill="${C.orange}"/>
        <path d="M-30,-28 q-30,-50 10,-70" fill="none" stroke="${C.teal}" stroke-width="6" stroke-linecap="round"/></g>
    </g>`;
}

// ------------------------------------------------------------------ registry
const CHARACTERS = {
  rook: st => rook(st),
  pip: st => pig(st, 'pip'), marla: st => pig(st, 'marla'), gus: st => pig(st, 'gus'),
  honk: st => honk(st),
};
const CHAR_SEED = { rook: 3, pip: 11, marla: 17, gus: 23, honk: 29 };
