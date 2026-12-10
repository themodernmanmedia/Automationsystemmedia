// Rook Studio — timeline -> frame renderer. window.renderFrame(i) draws frame i into #stage.
let TL = null;

window.initStage = function (timeline, paperUrl) {
  TL = timeline;
  document.getElementById('defs').innerHTML = DEFS;
  document.getElementById('paper').src = paperUrl;
  return new Promise(r => { const im = document.getElementById('paper'); if (im.complete) r(true); else im.onload = () => r(true); });
};

function shotIndexAt(T) {
  const S = TL.shots;
  for (let i = 0; i < S.length; i++) if (T < S[i].start + S[i].dur) return i;
  return S.length - 1;
}

function speaking(id, T, shotId) {
  for (const ln of TL.lines) {
    if (ln.who !== id || ln.vo || ln.shot !== shotId) continue;
    if (T >= ln.start && T <= ln.end) {
      const i = Math.floor((T - ln.start) * TL.fps);
      return { talking: true, mouth: ln.env[Math.min(i, ln.env.length - 1)] || 0 };
    }
  }
  return { talking: false, mouth: 0 };
}

function cameraTransform(cam, lt, dur) {
  cam = cam || {};
  if (cam.cuts) { // hard cuts to new framings inside one shot: [{at, z, f}, ...]
    let i = 0; for (let j = 0; j < cam.cuts.length; j++) if (lt >= cam.cuts[j].at) i = j;
    const c = cam.cuts[i], end = i + 1 < cam.cuts.length ? cam.cuts[i + 1].at : dur;
    return cameraTransform(Object.assign({}, cam, c, { cuts: null }), lt - c.at, end - c.at);
  }
  const k = cam.ease === 'linear' ? clamp(lt / dur) : ease(lt / dur);
  const z = Array.isArray(cam.z) ? (Array.isArray(cam.z[0]) ? kfNum(cam.z, lt) : lerp(cam.z[0], cam.z[1], k)) : (cam.z || 1);
  let f = cam.f || [540, 960];
  if (Array.isArray(f[0])) f = [lerp(f[0][0], f[1][0], k), lerp(f[0][1], f[1][1], k)];
  let [fx, fy] = f;
  const hw = 540 / z, hh = 960 / z;
  if (!cam.free) { fx = clamp(fx, hw, 1080 - hw); fy = clamp(fy, hh, 1920 - hh); }
  const sx = cam.shake ? Math.sin(lt * 50) * cam.shake * Math.max(0, 1 - lt * 4) : 0;
  return `translate(${540 + sx},960) scale(${z}) translate(${-fx},${-fy})`;
}

function actorSvg(a, lt, T, shot) {
  const draw = CHARACTERS[a.id]; if (!draw) return '';
  const pose = kf(a.pose ?? 'rest', lt), expr = kf(a.expr ?? 'neutral', lt), hold = kf(a.hold ?? null, lt);
  const sp = speaking(a.id, T, shot.id);
  const st = {
    t: T + (CHAR_SEED[a.id] || 0), mouth: sp.mouth, talking: sp.talking,
    pose: pose.cur, posePrev: pose.prev, poseSince: pose.since,
    expr: expr.cur, hold: hold.cur, look: kf(a.look ?? null, lt).cur || undefined,
    blink: blinkAt(T, CHAR_SEED[a.id] || 1), glassesK: kfNum(a.glasses ?? 0, lt),
  };
  let x = kfNum(a.x, lt), y = kfNum(a.y, lt);
  if (a.enter) {
    const e = a.enter, k = easeOut((lt - (e.at || 0)) / (e.dur || .45));
    if (e.from === 'left') x = lerp(-300, x, k); if (e.from === 'right') x = lerp(1380, x, k);
    if (e.from === 'bottom') y = lerp(y + 700, y, k);
  }
  const s = kfNum(a.s ?? 1, lt), fc = kf(a.facing ?? 1, lt).cur;
  return `<g transform="translate(${x},${y}) scale(${s * fc},${s}) rotate(${a.rot || 0})">${draw(st)}</g>`;
}

function renderShot(shot, lt, T) {
  const sceneFn = SCENES[shot.bg] || SCENES.kitchen;
  const sc = sceneFn(lt, Object.assign({ file_no: TL.file_no }, shot.bgp || {}));
  const acts = shot.actors || [];
  const win = acts.filter(a => a.layer === 'window').map(a => actorSvg(a, lt, T, shot)).join('');
  const main = acts.filter(a => a.layer !== 'window' && a.layer !== 'front').map(a => actorSvg(a, lt, T, shot)).join('');
  const fronts = acts.filter(a => a.layer === 'front').map(a => actorSvg(a, lt, T, shot)).join('');
  const props = (shot.props || []).map(p => (PROPS[p.type] ? PROPS[p.type](p, lt) : '')).join('');
  const propsFront = (shot.propsFront || []).map(p => (PROPS[p.type] ? PROPS[p.type](p, lt) : '')).join('');
  const winC = sc.winClip ? (() => { const id = uid('wc'), [x, y, w, h] = sc.winClip; return `<clipPath id="${id}"><rect x="${x}" y="${y}" width="${w}" height="${h}"/></clipPath><g clip-path="url(#${id})">${win}</g>`; })() : win;
  const world = `<g transform="${cameraTransform(shot.camera, lt, shot.dur)}">${sc.back}${winC}${sc.mid}${main}${props}${sc.front}${fronts}${propsFront}</g>`;
  const ov = (shot.overlays || []).map(o => (OVERLAYS[o.type] && !(o.until != null && lt >= o.until) ? OVERLAYS[o.type](o, lt) : '')).join('');
  return world + ov;
}

function captionSvg(T) {
  for (const ln of TL.lines) {
    if (!ln.caption || T < ln.start - .05 || T > ln.end + .25) continue;
    let ch = null;
    for (const c of ln.chunks) if (T >= c.start - .03 && T < c.end + (c === ln.chunks[ln.chunks.length - 1] ? .25 : 0)) ch = c;
    if (!ch) continue;
    const k = easeBack((T - ch.start + .03) / .12);
    const shot = TL.shots[shotIndexAt(T)];
    const y = shot.capY || 1430;
    const words = ch.text.split(' ');
    const size = ch.text.length > 16 ? 70 : 80;
    const hi = w => /\d|“|"|'.*'/.test(w) ? C.mustard : C.cream;
    const tspans = words.map((w, i) => `<tspan fill="${hi(w)}">${esc(w)}${i < words.length - 1 ? ' ' : ''}</tspan>`).join('');
    return `<g transform="translate(540,${y}) scale(${clamp(k, 0, 1.1)})"><text x="0" y="0" text-anchor="middle" font-family="Inter" font-weight="900"
      font-size="${size}" stroke="${C.ink}" stroke-width="16" stroke-linejoin="round" paint-order="stroke" letter-spacing="1">${tspans}</text></g>`;
  }
  return '';
}

window.renderFrame = function (i) {
  resetUid();
  const T = i / TL.fps;
  const si = shotIndexAt(T), shot = TL.shots[si], lt = T - shot.start;
  let body = renderShot(shot, lt, T);
  const tr = shot.transition || 'cut';
  if (tr === 'wipe' && si > 0 && lt < .45) {
    const prev = TL.shots[si - 1], k = easeOut(lt / .45), yy = 1920 * (1 - k);
    const id = uid('w');
    body = renderShot(prev, prev.dur - .001, T) +
      `<clipPath id="${id}"><rect x="0" y="${yy}" width="1080" height="1920"/></clipPath><g clip-path="url(#${id})">${body}</g>
       <rect x="0" y="${yy - 14}" width="1080" height="14" fill="${C.ink}" opacity=".25"/>`;
  }
  if (tr === 'fade' && si > 0 && lt < .3) body = `<g opacity="${lt / .3}">${body}</g>`;
  const paperOp = shot.mode === 'archive' ? .95 : shot.mode === 'card' ? .7 : .35;
  document.getElementById('paper').style.opacity = paperOp;
  document.getElementById('stage').innerHTML = body + (shot.captions === false ? '' : captionSvg(T));
  return { shot: shot.id, lt };
};
