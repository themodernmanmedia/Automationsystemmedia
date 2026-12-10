#!/usr/bin/env python3
"""Rook Studio — audio stage.

episode.json  ->  <out>/timeline.json  +  <out>/master.wav  +  <out>/paper.png

* Voices: Kokoro-82M (local, offline) per line, cached by content hash.
* Timeline: each shot lasts as long as its lines need (or `min`), plus `hold`.
* Lip-sync: per-frame mouth-open envelope from each line's loudness.
* Captions: 1-4 word chunks with estimated word timings.
* Music: a synthesized 60s jazz-library loop (bass, vibraphone, brushes, ride),
  ducked under dialogue, with an optional "drop" for the thesis line.
* SFX: synthesized (stamp, thunk, ding, paper, whoosh, pop, tap, tick, clink,
  sizzle, drawer, flash).
Nothing here calls a paid or remote service.
"""
import hashlib, json, os, re, sys
import numpy as np
import soundfile as sf

SR = 24000
CACHE = os.environ.get('ROOK_STUDIO_CACHE', os.path.expanduser('~/.cache/rook-studio'))

# Voice casting. tempo heard = speed * pitch (pitch is a resample factor).
CAST = {
    'rook':  dict(voice='am_michael', speed=1.0, pitch=0.95, gain=1.0),
    'pip':   dict(voice='af_sky',     speed=0.86, pitch=1.18, gain=0.95),
    'marla': dict(voice='af_bella',   speed=1.00, pitch=1.03, gain=0.95),
    'gus':   dict(voice='am_puck',    speed=1.04, pitch=0.95, gain=0.95),
    'honk':  dict(voice='bf_isabella', speed=0.98, pitch=1.07, gain=0.95),
}
LEAD, GAP, TAIL = 0.20, 0.30, 0.45
rng = np.random.default_rng(7)


# ---------------------------------------------------------------- utilities
def resample(x, factor):
    """Play back `factor` times faster (pitch * factor, length / factor)."""
    if abs(factor - 1) < 1e-3:
        return x
    n = int(len(x) / factor)
    return np.interp(np.arange(n) * factor, np.arange(len(x)), x).astype(np.float32)


def trim(x, thr=0.01, pad=0.03):
    idx = np.where(np.abs(x) > thr)[0]
    if len(idx) == 0:
        return x
    a = max(0, idx[0] - int(pad * SR)); b = min(len(x), idx[-1] + int(pad * SR))
    return x[a:b]


def env(n, attack, tau):
    t = np.arange(n) / SR
    e = np.exp(-t / tau)
    a = int(attack * SR)
    if a > 0:
        e[:a] *= np.linspace(0, 1, a)
    return e


def lp_fast(x, a):
    """Moving-average low-pass; window = 1/a samples (a in (0,1], smaller = darker/smoother)."""
    k = int(max(1, round(1 / a)))
    c = np.cumsum(np.concatenate([np.zeros(k), x]))
    return ((c[k:] - c[:-k]) / k).astype(np.float32)


def hp(x, a):
    return (x - lp_fast(x, a)).astype(np.float32)


def noise(n):
    return rng.standard_normal(n).astype(np.float32)


def sine(f, n, phase=0.0):
    return np.sin(2 * np.pi * f * np.arange(n) / SR + phase).astype(np.float32)


def add(buf, sig, at):
    i = int(at * SR)
    if i >= len(buf):
        return
    j = min(len(buf), i + len(sig))
    buf[i:j] += sig[: j - i]


# ---------------------------------------------------------------- SFX
def sfx(name, dur=1.0):
    n = lambda s: int(s * SR)
    if name == 'stamp':
        a = sine(70, n(.25)) * env(n(.25), .002, .07) * 1.0
        b = lp_fast(noise(n(.12)), .3) * env(n(.12), .001, .02) * 1.2
        out = np.zeros(n(.25), np.float32); out += a; out[:len(b)] += b
        return out * .9
    if name == 'thunk':
        return (sine(95, n(.3)) * env(n(.3), .002, .06) + lp_fast(noise(n(.3)), .15) * env(n(.3), .001, .03)) * .9
    if name == 'ding':
        L = n(1.6); e = env(L, .001, .45)
        return (sine(2093, L) + .5 * sine(4186, L) * env(L, .001, .2) + .3 * sine(5274, L) * env(L, .001, .1)) * e * .35
    if name == 'paper':
        L = n(.45); s = hp(noise(L), .2) * np.sin(np.linspace(0, np.pi, L)) ** 2
        return s * .25
    if name == 'whoosh':
        L = n(.5); w = np.sin(np.linspace(0, np.pi, L)) ** 3
        return lp_fast(noise(L), .08) * w * .7
    if name == 'pop':
        L = n(.12); f = np.linspace(900, 300, L)
        return np.sin(2 * np.pi * np.cumsum(f) / SR).astype(np.float32) * env(L, .001, .03) * .5
    if name == 'tap':
        L = n(.12)
        return (lp_fast(noise(L), .25) * env(L, .0005, .012) + sine(420, L) * env(L, .0005, .02) * .4) * 1.1
    if name == 'tick':
        L = n(.05)
        return hp(noise(L), .3) * env(L, .0003, .006) * .6
    if name == 'clink':
        L = n(.6)
        return (sine(3150, L) + .6 * sine(4730, L) + .3 * sine(6210, L)) * env(L, .0005, .08) * .18
    if name == 'sizzle':
        L = n(dur); s = hp(noise(L), .5) * (0.6 + 0.4 * (rng.random(L) > .985))
        fade = np.minimum(1, np.minimum(np.arange(L), L - np.arange(L)) / (.15 * SR))
        return s * fade * .12
    if name == 'drawer':
        L = n(.55); slide = lp_fast(noise(L), .05) * np.sin(np.linspace(0, np.pi, L)) * .5
        out = np.zeros(n(.8), np.float32); out[:L] += slide
        out[L - n(.05):L - n(.05) + n(.3)] += sfx('thunk')[:n(.3)]
        return out
    if name == 'flash':
        L = n(.25)
        return hp(noise(L), .4) * env(L, .001, .05) * .3
    raise ValueError('unknown sfx ' + name)


# ---------------------------------------------------------------- music
NOTE = {'C': 0, 'C#': 1, 'Db': 1, 'D': 2, 'D#': 3, 'Eb': 3, 'E': 4, 'F': 5, 'F#': 6, 'Gb': 6,
        'G': 7, 'G#': 8, 'Ab': 8, 'A': 9, 'A#': 10, 'Bb': 10, 'B': 11}


def hz(name, octave):
    return 440.0 * 2 ** ((NOTE[name] + 12 * (octave + 1) - 69) / 12)


PROG = [  # (bass walk, vibes chord) per bar, key of F, ii-V-I-VI
    (['G', 'Bb', 'D', 'C#'], [('G', 3), ('Bb', 3), ('D', 4), ('F', 4)]),
    (['C', 'E', 'G', 'Bb'], [('C', 4), ('E', 4), ('G', 4), ('Bb', 4)]),
    (['F', 'A', 'C', 'E'], [('F', 3), ('A', 3), ('C', 4), ('E', 4)]),
    (['D', 'F#', 'A', 'Ab'], [('D', 4), ('F#', 4), ('A', 4), ('C', 5)]),
]


def bass_note(f, L):
    e = env(L, .004, .32)
    return (sine(f, L) + .35 * sine(2 * f, L) + .12 * sine(3 * f, L)) * e


def vibe_note(f, L):
    t = np.arange(L) / SR
    trem = 1 - .28 * (0.5 + 0.5 * np.sin(2 * np.pi * 5.2 * t))
    return (sine(f, L) + .18 * sine(4 * f, L) * env(L, .001, .15)) * env(L, .003, 1.1) * trem


def music(total, bpm=96):
    beat = 60.0 / bpm
    out = np.zeros(int(total * SR) + SR * 4, np.float32)
    bars = int(total / (4 * beat)) + 2
    for b in range(bars):
        walk, chord = PROG[b % 4]
        t0 = b * 4 * beat
        for k, nm in enumerate(walk):
            add(out, .55 * bass_note(hz(nm, 2), int(beat * SR * .95)), t0 + k * beat)
        for hit in (0.0, 1.5 + (0.17 if b % 2 else 0)):
            for nm, o in chord:
                add(out, .09 * vibe_note(hz(nm, o), int(1.8 * SR)), t0 + hit * beat + rng.random() * .01)
        for k in range(4):  # brushes: swish on every beat, accent 2 and 4
            L = int(beat * SR * .7)
            sw = lp_fast(noise(L), .35) * np.sin(np.linspace(0, np.pi, L)) ** 2
            add(out, sw * (.06 if k % 2 else .035), t0 + k * beat)
        for k, sub in enumerate([0, 1, 1 + 2 / 3, 2, 3, 3 + 2 / 3]):  # ride "ting ting-a ting"
            L = int(.18 * SR)
            ride = (hp(noise(L), .45) * .5 + sine(3150, L) * .25 + sine(4730, L) * .2) * env(L, .001, .07)
            add(out, ride * .03, t0 + sub * beat)
    return out


def final_chord():
    out = np.zeros(int(3.5 * SR), np.float32)
    for nm, o in [('F', 2)]:
        out += .5 * bass_note(hz(nm, o), len(out)) * env(len(out), .004, 1.2)
    for nm, o in [('F', 3), ('A', 3), ('C', 4), ('E', 4), ('G', 4)]:
        out += .1 * vibe_note(hz(nm, o), len(out))
    return out


# ---------------------------------------------------------------- TTS
_k = None


def kokoro():
    global _k
    if _k is None:
        from kokoro_onnx import Kokoro
        m = os.path.join(CACHE, 'kokoro')
        _k = Kokoro(os.path.join(m, 'model.onnx'), os.path.join(m, 'voices.npz'))
    return _k


def speak(text, who, cast, cache_dir):
    c = dict(CAST.get(who, CAST['rook'])); c.update(cast.get(who, {}))
    tts_text = text.replace('…', '...').replace('—', ', ')
    key = hashlib.sha1(json.dumps([tts_text, c], sort_keys=True).encode()).hexdigest()[:16]
    path = os.path.join(cache_dir, key + '.wav')
    if os.path.exists(path):
        x, _ = sf.read(path, dtype='float32')
        return x
    lang = 'en-gb' if c['voice'].startswith('b') else 'en-us'
    s, sr = kokoro().create(tts_text, voice=c['voice'], speed=c['speed'], lang=lang)
    assert sr == SR, sr
    x = trim(np.asarray(s, np.float32))
    x = resample(x, c['pitch'])
    rms = np.sqrt(np.mean(x ** 2)) + 1e-9
    x = x * (0.085 / rms) * c.get('gain', 1.0)
    sf.write(path, x, SR)
    return x


def envelope(x, fps):
    hop = SR / fps
    nf = int(np.ceil(len(x) / hop))
    v = np.array([np.sqrt(np.mean(x[int(i * hop):int((i + 1) * hop)] ** 2) + 1e-12) for i in range(nf)])
    ref = np.percentile(v, 92) + 1e-9
    m = np.clip((v / ref - 0.12) / 0.75, 0, 1)
    m = np.convolve(m, [0.25, 0.5, 0.25], mode='same')
    return [round(float(a), 3) for a in m]


def chunk_words(text, start, dur):
    clean = re.sub(r'\s+', ' ', text.strip())
    words = clean.split(' ')
    w = [len(re.sub(r'[^\w]', '', x)) + 2 + (4 if re.search(r'[,.?!…;:—]$', x) else 0) for x in words]
    tot = float(sum(w)); t = start; times = []
    for x, k in zip(words, w):
        d = dur * k / tot; times.append((x, t, t + d)); t += d
    chunks, cur = [], []
    for i, (x, a, b) in enumerate(times):
        cur.append((x, a, b))
        n_chars = sum(len(c[0]) + 1 for c in cur)
        brk = re.search(r'[,.?!…;:—]$', x) or len(cur) >= 4 or n_chars > 18
        nxt = times[i + 1][0] if i + 1 < len(times) else ''
        if len(cur) == 1 and len(x) <= 3 and nxt and not re.search(r'[,.?!…]$', x):
            brk = False  # don't strand tiny words
        if brk or i == len(times) - 1:
            chunks.append({'text': ' '.join(c[0] for c in cur), 'start': round(cur[0][1], 3), 'end': round(cur[-1][2], 3)})
            cur = []
    for i in range(len(chunks) - 1):
        chunks[i]['end'] = chunks[i + 1]['start']
    return chunks


# ---------------------------------------------------------------- shot helpers
def expand_set(shot, sets):
    """A shot may name a reusable "set" (bg + actors + props) and override per actor via "act"."""
    if 'set' not in shot:
        return shot
    import copy
    base = copy.deepcopy(sets[shot['set']])
    out = dict(base); out.update({k: v for k, v in shot.items() if k not in ('set', 'act', 'hide')})
    acts = []
    for a in base.get('actors', []):
        if a['id'] in shot.get('hide', []):
            continue
        a = dict(a); a.update(shot.get('act', {}).get(a['id'], {})); acts.append(a)
    out['actors'] = acts + shot.get('actors', [])
    for k in ('props', 'propsFront'):
        out[k] = base.get(k, []) + shot.get(k, []) if k not in shot else shot[k]
    return out


KF_KEYS = {'pose', 'hold', 'glasses', 'expr', 'flip', 'x', 'y', 's', 'z', 'reveal', 'drawer', 'pageIn', 'look', 'facing'}


def resolve_neg(obj, dur, key=None):
    """Keyframe times < 0 count back from the shot's end; sfx/overlay 'at' < 0 likewise."""
    if isinstance(obj, dict):
        o = {k: resolve_neg(v, dur, k) for k, v in obj.items()}
        if 'at' in o and isinstance(o['at'], (int, float)) and o['at'] < 0:
            o['at'] = round(dur + o['at'], 3)
        return o
    if isinstance(obj, list):
        if key in KF_KEYS and obj and all(isinstance(x, list) and len(x) == 2 and isinstance(x[0], (int, float)) for x in obj):
            return [[round(dur + a, 3) if a < 0 else a, b] for a, b in obj]
        return [resolve_neg(v, dur, key) for v in obj]
    return obj


# ---------------------------------------------------------------- main
def main(ep_path, out):
    ep = json.load(open(ep_path))
    fps = ep.get('fps', 30)
    os.makedirs(out, exist_ok=True)
    cdir = os.path.join(out, 'cache'); os.makedirs(cdir, exist_ok=True)
    cast = ep.get('cast', {})

    t = 0.0; shots = []; lines = []; voice_clips = []
    for s in [expand_set(x, ep.get('sets', {})) for x in ep['shots']]:
        st = t; lt = LEAD if s.get('lines') else 0
        for ln in s.get('lines', []):
            x = speak(ln['text'], ln['who'], cast, cdir)
            d = len(x) / SR
            a = st + lt + ln.get('delay', 0)
            lines.append({'shot': s['id'], 'who': ln['who'], 'text': ln['text'], 'start': round(a, 3),
                          'end': round(a + d, 3), 'vo': ln.get('vo', False),
                          'caption': ln.get('caption', True),
                          'env': envelope(x, fps), 'chunks': chunk_words(ln['text'], a, d)})
            voice_clips.append((a, x))
            lt += ln.get('delay', 0) + d + GAP
        need = (lt - GAP + TAIL) if s.get('lines') else 0
        dur = max(s.get('min', 1.5), need) + s.get('hold', 0)
        s = resolve_neg(s, dur)
        shots.append(dict(s, start=round(st, 3), dur=round(dur, 3)))
        t += dur
    total = t

    # voice bus + ducking envelope
    voice = np.zeros(int(total * SR) + SR, np.float32)
    duck = np.ones_like(voice)
    for a, x in voice_clips:
        add(voice, x, a)
        i, j = int(a * SR), int(a * SR) + len(x)
        duck[max(0, i - int(.12 * SR)):j + int(.2 * SR)] = 0.42
    duck = lp_fast(duck, 1 / (0.15 * SR))
    duck = np.concatenate([duck, np.ones(len(voice) - len(duck), np.float32)])[:len(voice)]

    # music bed with optional drop/resume
    mcfg = ep.get('music', {})
    mus = music(total, mcfg.get('bpm', 96))[:len(voice)]
    gate = np.ones_like(mus)
    by_id = {s['id']: s for s in shots}
    if mcfg.get('drop_at') in by_id:
        d0 = by_id[mcfg['drop_at']]['start']
        d1 = by_id[mcfg['resume_at']]['start'] if mcfg.get('resume_at') in by_id else total
        i0, i1 = int(d0 * SR), int(d1 * SR)
        gate[i0:i1] = 0
        gate = lp_fast(gate, 1 / (0.25 * SR))
        gate = np.concatenate([gate, np.ones(len(mus) - len(gate), np.float32)])[:len(mus)]
        held = vibe_note(hz('F', 4), int(min(4.0, d1 - d0 + .5) * SR)) * .12
        add(mus, held, d0)  # single held note under the thesis
    mus = mus * gate * duck * mcfg.get('gain', 0.55)
    end_chord = final_chord() * mcfg.get('gain', 0.55)
    add(mus, end_chord, max(0, total - 3.0))
    fade = int(1.0 * SR); mus[int(total * SR) - fade:int(total * SR)] *= np.linspace(1, 0.4, fade)

    # sfx bus
    fx = np.zeros_like(voice)
    for s in shots:
        for e in s.get('sfx', []):
            add(fx, sfx(e['name'], e.get('dur', 1.0)) * e.get('gain', 1.0), s['start'] + e.get('at', 0))
        if s.get('transition') == 'wipe':
            add(fx, sfx('whoosh') * .6, s['start'])

    mix = voice + mus + fx
    mix = np.tanh(mix * 1.1) / np.tanh(1.1)
    mix = mix[:int(total * SR)]
    mix = mix / (np.max(np.abs(mix)) + 1e-9) * 0.89
    sf.write(os.path.join(out, 'master.wav'), mix, SR)

    paper(os.path.join(out, 'paper.png'), ep.get('width', 1080), ep.get('height', 1920))
    tl = {'id': ep.get('id'), 'title': ep.get('title'), 'fps': fps, 'width': ep.get('width', 1080),
          'height': ep.get('height', 1920), 'duration': round(total, 3), 'frames': int(round(total * fps)),
          'file_no': ep.get('file_no', '001'), 'shots': shots, 'lines': lines}
    json.dump(tl, open(os.path.join(out, 'timeline.json'), 'w'))
    print(f"timeline: {len(shots)} shots, {len(lines)} lines, {total:.1f}s -> {out}")


def paper(path, w, h):
    if os.path.exists(path):
        return
    from PIL import Image, ImageFilter
    r = np.random.default_rng(3)
    low = Image.fromarray((r.random((h // 24, w // 24)) * 255).astype(np.uint8)).resize((w, h), Image.BICUBIC)
    low = np.asarray(low.filter(ImageFilter.GaussianBlur(30)), np.float32) / 255 - .5
    fine = r.standard_normal((h, w)).astype(np.float32)
    fib = np.asarray(Image.fromarray(((fine * 40) + 128).clip(0, 255).astype(np.uint8))
                     .filter(ImageFilter.GaussianBlur(0.7)), np.float32) / 255 - .5
    lum = 1 - 0.10 * (low + .5) + 0.10 * fib
    spk = r.random((h, w)) > 0.9993
    lum[spk] -= .25
    base = np.array([255, 251, 240], np.float32)
    img = (base[None, None, :] * lum[..., None]).clip(0, 255).astype(np.uint8)
    Image.fromarray(img).save(path)


if __name__ == '__main__':
    if len(sys.argv) != 3:
        sys.exit('usage: audio.py episode.json outdir')
    main(sys.argv[1], sys.argv[2])
