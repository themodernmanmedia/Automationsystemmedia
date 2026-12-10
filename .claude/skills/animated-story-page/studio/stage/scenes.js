// Rook Studio — backgrounds, archive illustrations, props, overlays. World = 1080 x 1920.
// A background returns { back, mid, front } SVG strings; actors are drawn between mid and front
// (actors with layer:"window" are drawn between back and mid).

// ------------------------------------------------------------------ static defs (patterns)
const DEFS = `
<pattern id="wp" width="120" height="120" patternUnits="userSpaceOnUse">
  <path d="M60,38 L64,56 L82,60 L64,64 L60,82 L56,64 L38,60 L56,56 Z" fill="#3B7C80"/>
  <circle cx="0" cy="0" r="5" fill="#3B7C80"/><circle cx="120" cy="0" r="5" fill="#3B7C80"/>
  <circle cx="0" cy="120" r="5" fill="#3B7C80"/><circle cx="120" cy="120" r="5" fill="#3B7C80"/></pattern>
<pattern id="dotsT" width="12" height="12" patternUnits="userSpaceOnUse" patternTransform="rotate(30)"><circle cx="6" cy="6" r="2.6" fill="${C.teal}"/></pattern>
<pattern id="dotsO" width="12" height="12" patternUnits="userSpaceOnUse" patternTransform="rotate(15)"><circle cx="6" cy="6" r="2.6" fill="${C.orange}"/></pattern>
<pattern id="dotsTs" width="9" height="9" patternUnits="userSpaceOnUse" patternTransform="rotate(30)"><circle cx="4.5" cy="4.5" r="1.4" fill="${C.teal}"/></pattern>
<pattern id="dotsOs" width="9" height="9" patternUnits="userSpaceOnUse" patternTransform="rotate(15)"><circle cx="4.5" cy="4.5" r="1.4" fill="${C.orange}"/></pattern>
<pattern id="planks" width="1080" height="70" patternUnits="userSpaceOnUse"><rect width="1080" height="70" fill="${C.woodD}"/><path d="M0,68 H1080 M260,0 V68 M700,0 V68" stroke="#6F4421" stroke-width="4"/></pattern>
`;

// ------------------------------------------------------------------ riso / archive helpers
const PAL_O = { c: C.orange, d: 'url(#dotsO)', ds: 'url(#dotsOs)', k: C.cream };
const PAL_T = { c: C.teal, d: 'url(#dotsT)', ds: 'url(#dotsTs)', k: C.cream };
function riso(fn) { // two-colour misregistered print
  return `<g transform="translate(8,6)" opacity=".9">${fn(PAL_O)}</g><g style="mix-blend-mode:multiply">${fn(PAL_T)}</g>`;
}
function paperBg() { return `<rect x="-200" y="-200" width="1480" height="2320" fill="${C.cream}"/>`; }

// Generic period silhouettes (no real likenesses). Origin = feet.
function figure(P, type, t = 0, o = {}) {
  const c = P.c, k = P.k;
  if (type === 'tophat') { const w = Math.sin(t * 6) * 4;
    return `<rect x="-26" y="-372" width="52" height="64" fill="${c}"/><rect x="-46" y="-314" width="92" height="10" rx="4" fill="${c}"/>
    <circle cx="0" cy="-270" r="34" fill="${c}"/><path d="M-14,-256 q14,10 28,0" stroke="${k}" stroke-width="5" fill="none"/>
    <path d="M-70,-226 Q0,-246 70,-226 L${92 + w},-90 Q0,-60 ${-92 - w},-90 Z" fill="${c}"/>
    <ellipse cx="0" cy="-150" rx="${60 + w}" ry="58" fill="${P.d}"/>
    <rect x="-44" y="-96" width="30" height="96" fill="${c}"/><rect x="14" y="-96" width="30" height="96" fill="${c}"/>
    <path d="M-60,-200 q60,40 70,60" stroke="${k}" stroke-width="12" fill="none" stroke-linecap="round"/>
    ${[0, 1, 2].map(i => `<path d="M${-10 + i * 18},-${330 + i * 6 + Math.sin(t * 5 + i) * 6} q8,-10 0,-20 q-8,-10 0,-20" stroke="${c}" stroke-width="5" fill="none" opacity=".8"/>`).join('')}`; }
  if (type === 'doctor') return `<circle cx="0" cy="-280" r="36" fill="${c}"/>
    <circle cx="-13" cy="-286" r="9" fill="none" stroke="${k}" stroke-width="3.5"/><circle cx="13" cy="-286" r="9" fill="none" stroke="${k}" stroke-width="3.5"/>
    <path d="M-4,-286 h8" stroke="${k}" stroke-width="3"/><path d="M-14,-262 q14,-8 28,0" stroke="${k}" stroke-width="4" fill="none"/>
    <path d="M-12,-252 Q0,-218 12,-252 Z" fill="${c}"/>
    <path d="M-72,-232 Q0,-252 72,-232 L84,-20 L-84,-20 Z" fill="${k}" stroke="${c}" stroke-width="7"/>
    <path d="M0,-240 V-30" stroke="${c}" stroke-width="5"/>${[-200, -160, -120].map(y => `<circle cx="10" cy="${y}" r="5" fill="${c}"/>`).join('')}
    <rect x="-42" y="-24" width="30" height="24" fill="${c}"/><rect x="12" y="-24" width="30" height="24" fill="${c}"/>`;
  if (type === 'pr') return `<path d="M-48,-300 L48,-300 L38,-334 L-38,-334 Z" fill="${c}"/><ellipse cx="0" cy="-300" rx="64" ry="10" fill="${c}"/>
    <circle cx="0" cy="-262" r="32" fill="${c}"/>
    <path d="M-70,-226 Q0,-244 70,-226 L78,-60 L-78,-60 Z" fill="${c}"/><path d="M-20,-230 L0,-170 L20,-230 Z" fill="${k}"/>
    <path d="M-6,-224 L6,-224 L4,-180 L0,-172 L-4,-180 Z" fill="${c}"/>
    <rect x="-44" y="-62" width="34" height="62" fill="${c}"/><rect x="10" y="-62" width="34" height="62" fill="${c}"/>`;
  if (type === 'docHead') return `<path d="M-34,52 Q0,16 34,52 Z" fill="${c}"/><path d="M-8,24 L0,40 L8,24 Z" fill="${k}"/>
    <circle cx="0" cy="0" r="22" fill="${c}"/><path d="M-22,-8 H22" stroke="${k}" stroke-width="3"/>
    <circle cx="-8" cy="-9" r="9" fill="${k}" stroke="${c}" stroke-width="3"/><circle cx="-8" cy="-9" r="3" fill="${c}"/>`;
  return '';
}

// ------------------------------------------------------------------ PRESENT: kitchen
function kitchen(t, p = {}) {
  const back = `<rect x="-200" y="-200" width="1480" height="2320" fill="${C.teal}"/>
    <rect x="-200" y="-200" width="1480" height="1600" fill="url(#wp)"/>
    <rect x="-200" y="1400" width="1480" height="720" fill="${C.tealD}"/>
    <rect x="610" y="360" width="370" height="520" fill="${C.tealXL}"/>
    <circle cx="890" cy="480" r="52" fill="${C.mustard}"/>
    <path d="M610,800 L660,740 L720,800 Z M700,800 L780,700 L860,800 Z M820,800 L900,730 L980,800 Z" fill="${C.tealL}"/>
    <rect x="610" y="800" width="370" height="80" fill="${C.tealL}"/>
    ${[0, 1].map(i => `<ellipse cx="${700 + i * 160 + ((t * 12) % 60)}" cy="${420 + i * 40}" rx="46" ry="14" fill="${C.white}" opacity=".8"/>`).join('')}`;
  const scal = (x0, x1, y) => { let d = `M${x0},${y}`; for (let x = x0; x < x1; x += 40) d += ` q20,26 40,0`; return d; };
  const mid = `<rect x="596" y="346" width="398" height="548" fill="none" stroke="${C.cream}" stroke-width="22"/>
    <path d="M795,346 V894 M596,620 H994" stroke="${C.cream}" stroke-width="12"/>
    <rect x="570" y="890" width="450" height="26" rx="6" fill="${C.creamD}"/>
    <path d="M560,330 L700,330 L680,560 Q630,600 560,580 Z" fill="${C.orange}"/><path d="${scal(560, 700, 330)}" fill="none" stroke="${C.orangeD}" stroke-width="8"/>
    <path d="M1030,330 L890,330 L910,560 Q960,600 1030,580 Z" fill="${C.orange}"/>
    <rect x="540" y="310" width="510" height="22" rx="10" fill="${C.wood}"/>
    <g transform="translate(250,430)">${Array.from({ length: 12 }, (_, i) => `<path d="M0,0 L${Math.cos(i * Math.PI / 6) * 120},${Math.sin(i * Math.PI / 6) * 120}" stroke="${C.mustard}" stroke-width="7" stroke-linecap="round"/><circle cx="${Math.cos(i * Math.PI / 6) * 126}" cy="${Math.sin(i * Math.PI / 6) * 126}" r="9" fill="${C.mustard}"/>`).join('')}
      <circle r="62" fill="${C.cream}"/><circle r="6" fill="${C.ink}"/>
      <path d="M0,0 L${Math.cos(t * .2 - 1.2) * 44},${Math.sin(t * .2 - 1.2) * 44}" stroke="${C.ink}" stroke-width="6" stroke-linecap="round"/>
      <path d="M0,0 L${Math.cos(t * 2.4) * 52},${Math.sin(t * 2.4) * 52}" stroke="${C.orange}" stroke-width="3" stroke-linecap="round"/></g>
    <rect x="40" y="760" width="420" height="22" rx="6" fill="${C.wood}"/>
    ${[[70, 90, C.orange], [170, 120, C.cream], [290, 80, C.mustard], [380, 105, C.pink]].map(([x, h, c]) => `<rect x="${x}" y="${760 - h}" width="70" height="${h}" rx="12" fill="${c}"/><rect x="${x + 8}" y="${748 - h}" width="54" height="16" rx="5" fill="${C.woodD}"/>`).join('')}
    <path d="M540,-200 V170" stroke="${C.ink}" stroke-width="5"/>
    <path d="M460,250 Q540,140 620,250 Z" fill="${C.mustard}"/><ellipse cx="540" cy="250" rx="80" ry="12" fill="${C.mustardD}"/>
    <path d="M470,256 L360,1100 L720,1100 L610,256 Z" fill="${C.mustardL}" opacity=".07"/>`;
  const front = `<g transform="translate(0,-180)">
    <path d="M-60,1500 Q540,1440 1140,1500 L1140,1560 Q540,1500 -60,1560 Z" fill="${C.orange}"/>
    <path d="M-60,1470 Q540,1410 1140,1470 L1140,1505 Q540,1446 -60,1505 Z" fill="#E8834A"/>
    <path d="M-60,1556 Q540,1496 1140,1556 L1140,2300 L-60,2300 Z" fill="${C.mustard}"/>
    <path d="${(() => { let d = 'M-60,2280'; for (let x = -60; x < 1140; x += 60) d += ' q30,40 60,0'; return d + ' V2200 H-60 Z'; })()}" fill="${C.mustard}"/>
    ${(() => { let s = ''; for (let x = -40; x < 1140; x += 60) s += `<circle cx="${x}" cy="1740" r="8" fill="${C.cream}"/>`; return s; })()}
    ${p.table !== false ? `<ellipse cx="190" cy="1478" rx="110" ry="22" fill="${C.cream}"/><ellipse cx="190" cy="1476" rx="70" ry="12" fill="${C.creamD}"/>
    <ellipse cx="880" cy="1470" rx="90" ry="18" fill="${C.cream}"/>
    <g transform="translate(560,1440)"><path d="M-40,0 Q-46,-60 0,-66 Q46,-60 40,0 Z" fill="${C.cream}"/><rect x="-30" y="-52" width="60" height="10" fill="${C.teal}"/><path d="M-12,-66 q12,-16 24,0" fill="${C.orange}"/></g>` : ''}</g>`;
  return { back, mid, front, winClip: [610, 360, 370, 520] };
}

// ------------------------------------------------------------------ PRESENT: Rook's filing cabinet
function cabinet(t, p = {}) {
  const open = clamp(kfNum(p.drawer ?? 0, t));
  const pageIn = clamp(kfNum(p.pageIn ?? 0, t));
  const label = p.label || '001 · BREAKFAST';
  const X = 520, Y = 470, W = 470, H = 1290, cols = 3, rows = 8;
  const cw = W / cols, rh = H / rows;
  let drawers = '';
  for (let r = 0; r < rows; r++) for (let c = 0; c < cols; c++) {
    const x = X + c * cw + 10, y = Y + r * rh + 10;
    if (r === 3 && c === 0) continue;
    drawers += `<rect x="${x}" y="${y}" width="${cw - 20}" height="${rh - 20}" rx="6" fill="${C.wood}"/>
      <rect x="${x + cw / 2 - 40}" y="${y + 24}" width="60" height="26" rx="3" fill="${C.brass}"/><rect x="${x + cw / 2 - 36}" y="${y + 28}" width="52" height="18" fill="${C.cream}"/>
      <path d="M${x + cw / 2 - 36},${y + 78} q26,-22 52,0" fill="none" stroke="${C.brass}" stroke-width="7"/>`;
  }
  const dx = X + 10, dy = Y + 3 * rh + 10, dw = cw - 20, dh = rh - 20;
  const ext = open * 90;
  const drawer = `<rect x="${dx - ext * .5}" y="${dy + ext * .55}" width="${dw + ext}" height="${dh}" rx="6" fill="${C.woodD}"/>
    <rect x="${dx - ext * .35}" y="${dy + ext * .2}" width="${dw + ext * .7}" height="${dh * .5}" fill="${C.cream}"/>
    ${[0, 1, 2, 3].map(i => `<rect x="${dx - ext * .35 + 6 + i * 10}" y="${dy + ext * .2 - 20 + i * 4}" width="${dw + ext * .7 - 40}" height="30" fill="${i % 2 ? C.cream : C.creamD}" stroke="${C.tealL}" stroke-width="2"/>`).join('')}
    <rect x="${dx - ext * .5}" y="${dy + ext * .55 + dh * .35}" width="${dw + ext}" height="${dh * .65}" rx="6" fill="${C.wood}"/>
    <rect x="${dx + dw / 2 - 52}" y="${dy + ext * .55 + dh * .45}" width="104" height="30" rx="3" fill="${C.brass}"/>
    ${text(dx + dw / 2, dy + ext * .55 + dh * .45 + 22, label.split(' ')[0], { size: 20, weight: 900, fill: C.ink })}
    <path d="M${dx + dw / 2 - 30},${dy + ext * .55 + dh * .92} q30,-20 60,0" fill="none" stroke="${C.brass}" stroke-width="7"/>`;
  const pg = pageIn > 0 && pageIn < 1 ? (() => {
    const x = lerp(330, dx + dw / 2, pageIn), y = lerp(1160, dy + 20, pageIn) - Math.sin(pageIn * Math.PI) * 120;
    return `<g transform="translate(${x},${y}) rotate(${lerp(-10, 0, pageIn)}) scale(${lerp(1, .55, pageIn)})"><rect x="-62" y="-84" width="124" height="168" fill="${C.cream}" stroke="${C.creamD}" stroke-width="3"/>
      ${text(0, -52, 'GOOD HEALTH', { size: 18, weight: 900, fill: C.teal })}${[0, 1, 2, 3, 4].map(i => `<rect x="-48" y="${-30 + i * 18}" width="96" height="6" rx="2" fill="${i === 2 ? C.orange : C.tealL}"/>`).join('')}</g>`;
  })() : '';
  const back = `<rect x="-200" y="-200" width="1480" height="2320" fill="${C.teal}"/>
    <rect x="-200" y="-200" width="1480" height="1980" fill="url(#wp)"/>
    <rect x="-200" y="1780" width="1480" height="400" fill="url(#planks)"/>
    <rect x="${X - 30}" y="${Y - 50}" width="${W + 60}" height="50" rx="8" fill="${C.woodD}"/>
    <rect x="${X - 10}" y="${Y}" width="${W + 20}" height="${H}" fill="${C.woodD}"/>
    ${drawers}
    <rect x="${X}" y="${Y + H}" width="30" height="${1780 - Y - H}" fill="${C.ink}"/><rect x="${X + W - 30}" y="${Y + H}" width="30" height="${1780 - Y - H}" fill="${C.ink}"/>
    <g transform="translate(180,560)"><rect x="-90" y="-120" width="180" height="240" fill="${C.cream}"/><rect x="-74" y="-104" width="148" height="208" fill="${C.orange}"/>
      ${text(0, -20, 'KEEP', { size: 40, weight: 900, fill: C.cream })}${text(0, 24, 'THE', { size: 40, weight: 900, fill: C.cream })}${text(0, 68, 'RECEIPT', { size: 34, weight: 900, fill: C.cream })}</g>`;
  return { back, mid: '', front: drawer + pg };
}

// ------------------------------------------------------------------ ARCHIVE scenes (two-colour riso)
function stage(content) { return { back: paperBg() + riso(content), mid: '', front: '' }; }

const ARCHIVE = {
  feast(t) {
    return stage(P => `
      <rect x="-200" y="-200" width="1480" height="1300" fill="${P.ds}"/>
      <rect x="-200" y="820" width="1480" height="16" fill="${P.c}"/>
      <path d="M540,-200 V330" stroke="${P.c}" stroke-width="8"/>
      <g transform="translate(540,${360 + Math.sin(t * 1.3) * 4})"><path d="M-220,0 Q0,90 220,0" fill="none" stroke="${P.c}" stroke-width="12"/><circle r="26" fill="${P.c}"/>
        ${[-220, -110, 0, 110, 220].map(x => `<rect x="${x - 9}" y="${-70 + Math.abs(x) * .0}" width="18" height="60" fill="${P.c}"/><path d="M${x},-78 q-12,-20 0,-40 q12,20 0,40 Z" fill="${P.d}"/>`).join('')}</g>
      <g transform="translate(540,1070) scale(1.55)">${figure(P, 'tophat', t)}</g>
      <path d="M-100,1060 L1180,1060 L1260,1500 L-180,1500 Z" fill="${P.c}"/>
      <path d="M-100,1060 L1180,1060 L1200,1130 L-120,1130 Z" fill="${P.k}"/>
      ${(() => { let d = ''; for (let x = -180; x < 1260; x += 60) d += `<path d="M${x},1500 q30,40 60,0" fill="${P.c}"/>`; return d; })()}
      <g transform="translate(230,1010) scale(1.25)"><ellipse rx="150" ry="40" fill="${P.k}" stroke="${P.c}" stroke-width="8"/><ellipse cy="-36" rx="110" ry="70" fill="${P.c}"/><ellipse cx="-30" cy="-60" rx="40" ry="18" fill="${P.d}"/><rect x="90" y="-60" width="70" height="20" rx="10" fill="${P.k}" stroke="${P.c}" stroke-width="6"/></g>
      <g transform="translate(850,1020) scale(1.25)"><ellipse rx="130" ry="36" fill="${P.k}" stroke="${P.c}" stroke-width="8"/><path d="M-100,-6 Q0,-90 100,-6 Z" fill="${P.c}"/>${[-60, -20, 20, 60].map(x => `<path d="M${x},-6 L${x + 20},-60" stroke="${P.k}" stroke-width="6"/>`).join('')}</g>
      ${[[120, 1220], [420, 1250], [700, 1230], [960, 1260]].map(([x, y]) => `<g transform="translate(${x},${y})"><ellipse rx="70" ry="26" fill="${P.k}" stroke="${P.c}" stroke-width="6"/><ellipse cx="-18" rx="32" ry="16" fill="${P.k}" stroke="${P.c}" stroke-width="4"/><circle cx="-18" r="10" fill="${P.c}"/><ellipse cx="26" cy="2" rx="22" ry="12" fill="${P.d}"/></g>`).join('')}
      <g transform="translate(540,1390)"><rect x="-60" y="-50" width="120" height="70" rx="20" fill="${P.k}" stroke="${P.c}" stroke-width="7"/>${text(0, 0, 'PIE', { size: 30, weight: 900, fill: P.c })}</g>`);
  },
  sanitarium(t) {
    const flag = Math.sin(t * 4) * 10;
    return stage(P => `
      <rect x="-200" y="900" width="1480" height="1300" fill="${P.ds}"/>
      <rect x="60" y="420" width="960" height="560" fill="${P.c}"/>
      <path d="M40,420 L540,250 L1040,420 Z" fill="${P.c}"/>
      ${(() => { let w = ''; for (let r = 0; r < 4; r++) for (let c = 0; c < 10; c++) w += `<rect x="${100 + c * 90}" y="${470 + r * 115}" width="44" height="70" rx="20" fill="${P.k}"/>`; return w; })()}
      <rect x="470" y="820" width="140" height="160" rx="70" fill="${P.k}"/>
      ${[400, 450, 630, 680].map(x => `<rect x="${x}" y="760" width="22" height="220" fill="${P.k}"/>`).join('')}
      <path d="M540,250 V120" stroke="${P.c}" stroke-width="8"/><path d="M540,120 q40,${flag} 90,0 V180 q-50,${-flag} -90,0 Z" fill="${P.c}"/>
      <rect x="160" y="330" width="760" height="70" rx="10" fill="${P.k}" stroke="${P.c}" stroke-width="6"/>
      ${text(540, 378, 'BATTLE CREEK SANITARIUM', { size: 40, weight: 900, fill: P.c, ls: 2 })}
      <circle cx="0" cy="900" r="130" fill="${P.c}"/><circle cx="1080" cy="920" r="140" fill="${P.c}"/>
      <g transform="translate(330,1560) scale(1.5)">${figure(P, 'doctor', t)}</g>
      <g transform="translate(760,1480)"><rect x="-150" y="-12" width="300" height="24" rx="6" fill="${P.c}"/>
        ${[-90, 0, 90].map(x => `<g transform="translate(${x},-14)"><path d="M-40,0 Q0,46 40,0 Z" fill="${P.k}" stroke="${P.c}" stroke-width="6"/><path d="M-30,-2 Q0,-16 30,-2" fill="${P.d}"/></g>`).join('')}
        ${[0, 1, 2].map(i => `<path d="M${-90 + i * 90},-40 q-10,-${20 + Math.sin(t * 3 + i) * 6} 0,-40" stroke="${P.c}" stroke-width="5" fill="none" opacity=".7"/>`).join('')}</g>`);
  },
  flakes(t) {
    const ry = lerp(560, 1420, clamp((t - .4) / 4.2));
    const r = rnd(5); let fl = '';
    for (let y = 600; y < 1400; y += 44) for (let x = 230; x < 860; x += 52) {
      const jx = r() * 18, jy = r() * 14, rot = r() * 360, sz = .8 + r() * .5;
      if (y + 30 > ry) continue;
      const pop = clamp((ry - y - 30) / 120);
      fl += `<g transform="translate(${x + jx},${y + jy - pop * 8}) rotate(${rot}) scale(${sz})"><path d="M-22,-8 Q-4,-22 22,-6 Q10,14 -20,10 Z" fill="PALC"/><path d="M-10,-4 Q0,-10 10,-3" stroke="PALK" stroke-width="3" fill="none"/></g>`;
    }
    return stage(P => `
      <rect x="-200" y="-200" width="1480" height="2320" fill="${P.ds}"/>
      <rect x="150" y="520" width="780" height="960" rx="24" fill="${P.c}"/>
      <rect x="180" y="550" width="720" height="900" rx="12" fill="${P.k}"/>
      <rect x="200" y="${ry}" width="680" height="${Math.max(0, 1430 - ry)}" rx="40" fill="${P.d}"/>
      ${fl.replace(/PALC/g, P.c).replace(/PALK/g, P.k)}
      <g transform="translate(540,${ry})"><rect x="-400" y="-46" width="800" height="92" rx="46" fill="${P.k}" stroke="${P.c}" stroke-width="10"/>
        <path d="M-360,-18 H360" stroke="${P.c}" stroke-width="5" opacity=".6"/>
        <rect x="-500" y="-20" width="100" height="40" rx="20" fill="${P.c}"/><rect x="400" y="-20" width="100" height="40" rx="20" fill="${P.c}"/></g>`);
  },
  factory(t, p = {}) {
    const post = clamp((t - (p.postAt ?? 3)) / .5);
    let smoke = '';
    for (let s = 0; s < 3; s++) for (let i = 0; i < 4; i++) { const a = ((t * .35 + i / 4) % 1); smoke += `<circle cx="${250 + s * 220 + a * 60}" cy="${300 - a * 300}" r="${30 + a * 50}" fill="PALD" opacity="${1 - a}"/>`; }
    const belt = (t * 120) % 220;
    return stage(P => `
      <rect x="-200" y="-200" width="1480" height="700" fill="${P.ds}"/>
      ${smoke.replace(/PALD/g, P.d)}
      ${[250, 470, 690].map(x => `<rect x="${x - 30}" y="300" width="60" height="420" fill="${P.c}"/>`).join('')}
      <path d="M60,720 L60,560 L220,480 L220,560 L380,480 L380,560 L540,480 L540,560 L700,480 L700,560 L860,480 L1020,560 L1020,720 Z" fill="${P.c}"/>
      <rect x="60" y="700" width="960" height="420" fill="${P.c}"/>
      ${(() => { let w = ''; for (let r = 0; r < 3; r++) for (let c = 0; c < 8; c++) w += `<rect x="${110 + c * 112}" y="${760 + r * 110}" width="60" height="70" fill="${P.k}"/>`; return w; })()}
      <rect x="-200" y="1340" width="1480" height="40" fill="${P.c}"/>
      ${[0, 1, 2, 3, 4, 5, 6].map(i => { const x = -200 + i * 220 + belt; return `<g transform="translate(${x},1340)"><rect x="-60" y="-170" width="120" height="170" fill="${P.k}" stroke="${P.c}" stroke-width="7"/>
        <circle cx="0" cy="-120" r="26" fill="${P.d}"/>${text(0, -60, 'CORN', { size: 24, weight: 900, fill: P.c })}${text(0, -30, 'FLAKES', { size: 24, weight: 900, fill: P.c })}</g>`; }).join('')}
      ${[0, 1, 2, 3, 4, 5, 6, 7, 8, 9, 10, 11].map(i => `<circle cx="${-160 + i * 120}" cy="1400" r="22" fill="${P.k}" stroke="${P.c}" stroke-width="6"/>`).join('')}
      <g transform="translate(${lerp(1400, 800, easeOut(post))},1640) rotate(${lerp(20, 6, post)})"><rect x="-110" y="-280" width="220" height="280" fill="${P.c}"/>
        <rect x="-90" y="-250" width="180" height="120" fill="${P.k}"/>${text(0, -200, 'GRAPE-', { size: 38, weight: 900, fill: P.c })}${text(0, -156, 'NUTS', { size: 38, weight: 900, fill: P.c })}
        <rect x="-90" y="-110" width="180" height="90" fill="${P.d}"/></g>`);
  },
  magazine(t, p = {}) {
    const view = p.view || 'cover';
    if (view === 'cover') return stage(P => `
      <rect x="-200" y="-200" width="1480" height="2320" fill="${P.ds}"/>
      <g transform="translate(540,960) rotate(-3)"><rect x="-380" y="-560" width="760" height="1080" fill="${P.k}" stroke="${P.c}" stroke-width="12"/>
        <rect x="-340" y="-520" width="680" height="190" fill="${P.c}"/>
        ${text(0, -400, 'GOOD HEALTH', { size: 86, weight: 900, fill: P.k, ls: 2 })}
        ${text(0, -280, '1917', { size: 44, weight: 900, fill: P.c, ls: 6 })}
        <circle cx="0" cy="40" r="200" fill="${P.d}"/>
        ${Array.from({ length: 16 }, (_, i) => `<path d="M${Math.cos(i * Math.PI / 8) * 230},${40 + Math.sin(i * Math.PI / 8) * 230} L${Math.cos(i * Math.PI / 8) * 300},${40 + Math.sin(i * Math.PI / 8) * 300}" stroke="${P.c}" stroke-width="12" stroke-linecap="round"/>`).join('')}
        <path d="M-150,110 Q0,250 150,110 Z" fill="${P.c}"/><ellipse cx="0" cy="110" rx="150" ry="24" fill="${P.k}" stroke="${P.c}" stroke-width="6"/></g>`);
    // inside page with typewriter quote; p.reveal = keyframes 0..1
    const q = 'In many ways, the breakfast is the most important meal of the day…';
    const n = Math.floor(q.length * clamp(kfNum(p.reveal ?? [[0, 0], [5, 1]], t)));
    const shown = q.slice(0, n);
    const lines = []; let cur = '';
    for (const w of shown.split(' ')) { if ((cur + ' ' + w).trim().length > 20) { lines.push(cur.trim()); cur = w; } else cur += ' ' + w; }
    lines.push(cur.trim());
    return stage(P => `
      <rect x="-200" y="-200" width="1480" height="2320" fill="${P.ds}"/>
      <g transform="translate(540,960) rotate(2)"><rect x="-430" y="-640" width="860" height="1240" fill="${P.k}" stroke="${P.c}" stroke-width="10"/>
        ${text(-380, -560, 'GOOD HEALTH · 1917', { size: 30, weight: 900, fill: P.c, anchor: 'start', ls: 3 })}
        ${Array.from({ length: 6 }, (_, i) => `<rect x="-380" y="${-500 + i * 34}" width="${[760, 720, 760, 700, 740, 520][i]}" height="12" rx="4" fill="${P.c}" opacity=".55"/>`).join('')}
        <rect x="-400" y="-260" width="800" height="${90 + lines.length * 86}" fill="${P.d}"/>
        ${lines.map((l, i) => text(-370, -170 + i * 86, (i === 0 ? '“' : '') + l, { size: 62, weight: 800, fill: P.c, anchor: 'start', font: 'Liberation Serif', style: 'italic' })).join('')}
        ${Array.from({ length: 7 }, (_, i) => `<rect x="-380" y="${210 + i * 34}" width="${[760, 740, 760, 690, 760, 720, 480][i]}" height="12" rx="4" fill="${P.c}" opacity=".55"/>`).join('')}
        ${text(380, 560, '— Lenna Cooper, dietitian', { size: 34, weight: 700, fill: P.c, anchor: 'end', font: 'Liberation Serif', style: 'italic' })}</g>`);
  },
  bacon(t) {
    const phone = Math.sin(t * 10) * (t % 2 < .6 ? 4 : 0);
    return stage(P => `
      <rect x="-200" y="-200" width="1480" height="1300" fill="${P.ds}"/>
      <g transform="translate(780,520)"><rect x="-200" y="-200" width="400" height="320" fill="${P.k}" stroke="${P.c}" stroke-width="10"/>
        <path d="M-160,-140 L-60,-60 L40,-100 L160,60" fill="none" stroke="${P.c}" stroke-width="14" stroke-linejoin="round"/><path d="M160,60 l-40,-6 l26,-30 Z" fill="${P.c}"/>
        ${text(0, 100, 'BACON SALES', { size: 34, weight: 900, fill: P.c })}</g>
      <g transform="translate(300,1180) scale(1.5)">${figure(P, 'pr', t)}</g>
      <rect x="-100" y="1160" width="1280" height="60" fill="${P.c}"/><rect x="-100" y="1220" width="1280" height="900" fill="${P.d}"/>
      <g transform="translate(560,1160) rotate(${phone})"><rect x="-10" y="-120" width="20" height="120" fill="${P.c}"/><ellipse cy="-6" rx="46" ry="12" fill="${P.c}"/><circle cy="-130" r="24" fill="${P.c}"/></g>
      ${[0, 1, 2].map(r => [0, 1, 2, 3].map(c => `<g transform="translate(${700 + c * 100 - r * 10},${1150 - r * 68}) scale(1.15)"><rect x="-42" y="-58" width="84" height="58" rx="6" fill="${P.k}" stroke="${P.c}" stroke-width="6"/>${text(0, -20, 'BACON', { size: 17, weight: 900, fill: P.c })}</g>`).join('')).join('')}`);
  },
  survey(t) {
    let heads = '', ticks = '';
    const r = rnd(9);
    for (let row = 0; row < 7; row++) for (let c = 0; c < 8; c++) {
      const i = row * 8 + c, x = 140 + c * 115, y = 520 + row * 150;
      const at = .4 + i * .045, on = t > at, light = r() < .12;
      heads += `<g transform="translate(${x},${y})">${figure(PAL_T, 'docHead')}</g>`;
      if (on) ticks += `<g transform="translate(${x + 30},${y - 30}) scale(${easeBack((t - at) / .2)})">${light ? `<path d="M-14,-14 L14,14 M14,-14 L-14,14" stroke="${C.teal}" stroke-width="9" stroke-linecap="round"/>` : `<path d="M-16,0 L-4,14 L18,-16" fill="none" stroke="${C.orange}" stroke-width="10" stroke-linecap="round" stroke-linejoin="round"/>`}</g>`;
    }
    return { back: paperBg() + riso(P => `<rect x="-200" y="1580" width="1480" height="600" fill="${P.ds}"/>
      <g transform="translate(540,300)"><rect x="-400" y="-90" width="800" height="180" rx="20" fill="${P.k}" stroke="${P.c}" stroke-width="10"/>
      ${text(0, -10, 'LIGHT BREAKFAST', { size: 44, weight: 900, fill: P.c })}${text(0, 56, 'OR HEARTY?', { size: 52, weight: 900, fill: P.c })}</g>`) + heads + ticks, mid: '', front: '' };
  },
  newspaper(t) {
    const k = easeOut(t / .7);
    const steam = [0, 1, 2].map(i => `<path d="M${-60 + i * 60},-90 q-16,-${30 + Math.sin(t * 3 + i) * 10} 0,-60 q16,-30 0,-60" stroke="${C.teal}" stroke-width="6" fill="none" opacity=".6" stroke-linecap="round"/>`).join('');
    return stage(P => `
      <rect x="-200" y="-200" width="1480" height="2320" fill="${P.ds}"/>
      <g transform="translate(540,900) rotate(${lerp(-540, -4, k)}) scale(${lerp(.05, 1, k)})">
        <rect x="-440" y="-620" width="880" height="1180" fill="${P.k}" stroke="${P.c}" stroke-width="8"/>
        ${text(0, -520, 'THE MORNING CLARION', { size: 54, weight: 900, fill: P.c, font: 'Liberation Serif' })}
        <path d="M-400,-490 H400 M-400,-478 H400" stroke="${P.c}" stroke-width="5"/>
        ${text(0, -390, 'DOCTORS SAY:', { size: 76, weight: 900, fill: P.c, font: 'Liberation Serif' })}
        ${text(0, -300, 'EAT A HEARTY', { size: 96, weight: 900, fill: P.c, font: 'Liberation Serif' })}
        ${text(0, -200, 'BREAKFAST', { size: 110, weight: 900, fill: P.c, font: 'Liberation Serif' })}
        <rect x="-400" y="-150" width="420" height="380" fill="${P.d}"/>
        <g transform="translate(-190,60)"><ellipse rx="170" ry="70" fill="${P.k}" stroke="${P.c}" stroke-width="8"/>
          <path d="M-130,-14 q-10,-34 30,-38 q40,-10 50,20 q20,30 -20,40 q-50,10 -60,-22 Z" fill="${P.k}" stroke="${P.c}" stroke-width="5"/><circle cx="-84" cy="-10" r="17" fill="${P.c}"/>
          <path d="M-40,18 q0,-30 36,-28 q34,4 26,30 q-10,26 -40,20 q-24,-4 -22,-22 Z" fill="${P.k}" stroke="${P.c}" stroke-width="5"/><circle cx="-6" cy="14" r="15" fill="${P.c}"/>
          <g transform="rotate(-25,90,0)">${[0, 1, 2].map(i => `<path d="M40,${-34 + i * 26} q18,-10 36,0 t36,0 t36,0" stroke="${P.c}" stroke-width="15" fill="none" stroke-linecap="round"/>`).join('')}</g></g>
        ${Array.from({ length: 10 }, (_, i) => `<rect x="60" y="${-140 + i * 38}" width="${[340, 320, 340, 300, 340, 330, 340, 280, 340, 250][i]}" height="12" rx="4" fill="${P.c}" opacity=".5"/>`).join('')}
        ${Array.from({ length: 7 }, (_, i) => `<rect x="-400" y="${280 + i * 38}" width="${[800, 780, 800, 760, 800, 790, 520][i]}" height="12" rx="4" fill="${P.c}" opacity=".5"/>`).join('')}
      </g>${k >= 1 ? `<g transform="translate(350,960) rotate(-4)">${steam}</g>` : ''}`);
  },
  pamphlet(t) {
    const sun = Math.sin(t * .8) * 6;
    return stage(P => `
      <rect x="-200" y="-200" width="1480" height="2320" fill="${P.ds}"/>
      <g transform="translate(540,880) rotate(2)"><rect x="-360" y="-560" width="720" height="1060" fill="${P.k}" stroke="${P.c}" stroke-width="12"/>
        ${text(0, -430, 'EAT A GOOD', { size: 92, weight: 900, fill: P.c })}${text(0, -330, 'BREAKFAST', { size: 104, weight: 900, fill: P.c })}
        ${text(0, -250, 'to start a good day', { size: 54, weight: 700, fill: P.c, font: 'Liberation Serif', style: 'italic' })}
        <g transform="translate(0,${40 + sun})"><circle r="150" fill="${P.d}"/>${Array.from({ length: 12 }, (_, i) => `<path d="M${Math.cos(i * Math.PI / 6) * 175},${Math.sin(i * Math.PI / 6) * 175} L${Math.cos(i * Math.PI / 6) * 235},${Math.sin(i * Math.PI / 6) * 235}" stroke="${P.c}" stroke-width="14" stroke-linecap="round"/>`).join('')}</g>
        <path d="M-360,150 Q0,60 360,150 L360,320 L-360,320 Z" fill="${P.c}"/>
        <rect x="-300" y="380" width="600" height="80" fill="${P.c}"/>
        ${text(0, 432, 'U.S. DEPARTMENT OF AGRICULTURE', { size: 32, weight: 900, fill: P.k, ls: 1 })}</g>`);
  },
};

// ------------------------------------------------------------------ end card
function endcard(t, p = {}) {
  const k = easeBack(t / .5);
  return {
    back: `<rect x="-200" y="-200" width="1480" height="2320" fill="${C.cream}"/>
    <g transform="translate(540,880) scale(${k}) rotate(-3)">
      <rect x="-380" y="-250" width="760" height="500" rx="16" fill="${C.white}" stroke="${C.creamD}" stroke-width="6"/>
      <rect x="-380" y="-250" width="760" height="70" rx="16" fill="${C.orange}"/>
      ${text(0, -200, 'ROOK’S RECEIPTS', { size: 40, weight: 900, fill: C.cream, ls: 6 })}
      ${text(0, -60, `FILE No. ${p.file_no || '001'}`, { size: 74, weight: 900, fill: C.teal })}
      ${text(0, 50, p.subject || '', { size: 92, weight: 900, fill: C.ink, ls: 3 })}
      ${[0, 1].map(i => `<rect x="-300" y="${110 + i * 40}" width="600" height="6" fill="${C.tealL}"/>`).join('')}
    </g>
    ${text(540, 1300, 'Sources in the comments', { size: 44, weight: 700, fill: C.teal })}
    ${text(540, 1370, 'Stay curious.', { size: 44, weight: 900, fill: C.orange })}`, mid: '', front: '' };
}

const SCENES = {
  kitchen, cabinet, endcard,
  ...Object.fromEntries(Object.entries(ARCHIVE).map(([k, f]) => ['arch_' + k, f])),
};

// ------------------------------------------------------------------ props (world space)
const PROPS = {
  box(p, t) {
    const flip = kfNum(p.flip ?? 0, t); const sx = Math.cos(flip * Math.PI);
    const backSide = sx < 0;
    return `<g transform="translate(${p.x},${p.y}) rotate(${p.rot || 0}) scale(${(p.s || 1) * Math.max(.04, Math.abs(sx))},${p.s || 1})">
      <rect x="-90" y="-250" width="180" height="250" rx="6" fill="${backSide ? C.cream : C.mustard}"/>
      ${backSide ? `${text(0, -205, 'NUTRITION', { size: 26, weight: 900, fill: C.ink })}${Array.from({ length: 7 }, (_, i) => `<rect x="-70" y="${-180 + i * 24}" width="${[140, 120, 140, 100, 130, 140, 90][i]}" height="8" fill="${C.ink}" opacity=".5"/>`).join('')}` :
      `<circle cx="0" cy="-140" r="54" fill="${C.orange}"/>${Array.from({ length: 10 }, (_, i) => `<path d="M${Math.cos(i * Math.PI / 5) * 62},${-140 + Math.sin(i * Math.PI / 5) * 62} L${Math.cos(i * Math.PI / 5) * 82},${-140 + Math.sin(i * Math.PI / 5) * 82}" stroke="${C.orange}" stroke-width="8" stroke-linecap="round"/>`).join('')}
      <rect x="-90" y="-250" width="180" height="56" fill="${C.teal}"/>${text(0, -210, 'SUNNY', { size: 36, weight: 900, fill: C.cream })}
      ${text(0, -40, 'FLAKES', { size: 40, weight: 900, fill: C.teal })}<rect x="-80" y="-30" width="160" height="22" fill="${C.cream}"/>${text(0, -13, '“Most important meal!”', { size: 12, weight: 800, fill: C.ink })}`}</g>`;
  },
  bowl(p, t) {
    return `<g transform="translate(${p.x},${p.y}) scale(${p.s || 1})"><path d="M-90,-30 Q0,70 90,-30 Z" fill="${C.cream}"/><rect x="-86" y="-22" width="172" height="14" fill="${C.teal}"/>
      <ellipse cx="0" cy="-30" rx="90" ry="16" fill="${C.mustardL}"/>${[-40, -10, 25, 50].map((x, i) => `<ellipse cx="${x}" cy="${-34 + (i % 2) * 6}" rx="14" ry="7" fill="${C.mustard}"/>`).join('')}
      <path d="M30,-40 L110,-120" stroke="${C.creamD}" stroke-width="10" stroke-linecap="round"/></g>`;
  },
  chart(p, t) { return ''; },
};

// ------------------------------------------------------------------ overlays (screen space)
const OVERLAYS = {
  stamp(o, t) {
    const lt = t - (o.at || 0); if (lt < 0) return '';
    const k = clamp(lt / .16), s = lerp(2.4, 1, easeOut(k)), op = clamp(k * 2);
    return `<g transform="translate(${o.x || 540},${o.y || 300}) rotate(${o.rot ?? -7}) scale(${s})" opacity="${op * .95}">
      <rect x="-${o.w || 250}" y="-90" width="${2 * (o.w || 250)}" height="170" rx="14" fill="none" stroke="${C.orange}" stroke-width="12"/>
      <rect x="-${(o.w || 250) - 16}" y="-74" width="${2 * (o.w || 250) - 32}" height="138" rx="8" fill="none" stroke="${C.orange}" stroke-width="4"/>
      ${text(0, 38, o.text, { size: o.size || 118, weight: 900, fill: C.orange, ls: 4 })}</g>`;
  },
  label(o, t) {
    const lt = t - (o.at || 0); if (lt < 0) return '';
    const k = easeBack(lt / .35), w = o.w || (o.text.length * 22 + 80);
    return `<g transform="translate(${o.x || 540},${o.y || 1640}) rotate(${o.rot ?? -2}) scale(${k})">
      <rect x="${-w / 2}" y="-44" width="${w}" height="${o.sub ? 120 : 88}" rx="10" fill="${C.cream}" stroke="${C.ink}" stroke-width="5"/>
      <circle cx="${-w / 2 + 26}" cy="0" r="9" fill="${C.ink}"/>
      ${text(14, 14, o.text, { size: o.size || 38, weight: 900, fill: C.teal, ls: 1 })}
      ${o.sub ? text(14, 60, o.sub, { size: 28, weight: 700, fill: C.ink }) : ''}</g>`;
  },
  factcard(o, t) {
    const lt = t - (o.at || 0); if (lt < 0) return '';
    const k = easeBack(lt / .4);
    const rows = o.rows || [];
    return `<g transform="translate(${o.x || 540},${o.y || 560}) scale(${k}) rotate(-1.5)">
      <rect x="-420" y="-300" width="840" height="${170 + rows.length * 150}" rx="18" fill="${C.cream}" stroke="${C.ink}" stroke-width="6"/>
      <rect x="-420" y="-300" width="840" height="96" rx="18" fill="${C.teal}"/>
      ${text(0, -236, o.title || '', { size: 44, weight: 900, fill: C.cream, ls: 2 })}
      ${rows.map((r, i) => { const rk = clamp((lt - .5 - i * .6) / .3); return `<g opacity="${rk}" transform="translate(0,${-120 + i * 150})">
        ${text(-380, 0, r[0], { size: 40, weight: 700, fill: C.ink, anchor: 'start' })}
        ${text(380, 2, r[1], { size: 58, weight: 900, fill: r[2] || C.orange, anchor: 'end' })}
        <rect x="-380" y="34" width="760" height="4" fill="${C.creamD}"/></g>`; }).join('')}
      ${o.foot ? text(0, -300 + 170 + rows.length * 150 - 40, o.foot, { size: 26, weight: 700, fill: C.teal }) : ''}</g>`;
  },
  flash(o, t) { const lt = t - (o.at || 0); if (lt < 0 || lt > .25) return ''; return `<rect width="1080" height="1920" fill="${C.white}" opacity="${1 - lt / .25}"/>`; },
};
