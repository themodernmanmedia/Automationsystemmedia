"""Assemble EP3: burn captions onto rendered frames, build the audio mix, encode MP4.

python assemble.py <frames_root> <vo_dir> <out.mp4>
frames_root/s1..s8/f_0001.png ... (from ruletown.py), vo_dir/vo1..vo8.wav (narration)
"""
import os, sys, glob, wave, subprocess, tempfile, math
import numpy as np
from PIL import Image, ImageDraw, ImageFont

FPS, SR = 24, 44100
SECONDS = {1: 3.6, 2: 3.4, 3: 4.6, 4: 4.4, 5: 3.0, 6: 4.6, 7: 4.4, 8: 4.0}
N = {k: round(v * FPS) for k, v in SECONDS.items()}
CAPS = {
    1: ("In this town, whatever you draw comes ALIVE.", ["ALIVE."]),
    2: ("Mags drew a unicorn. She forgot a leg.", ["leg."]),
    3: ("Pip drew a dog. Everyone saw a potato. He named it Spud.", ["potato.", "Spud."]),
    4: ("Then the Mayor drew a giant robot… to keep the town safe.", ["robot…", "safe."]),
    5: ("Spoiler: the town was NOT safe.", ["NOT"]),
    6: ("So Pip drew one tiny thing. An eraser.", ["eraser."]),
    7: ("Spud saved the whole town. Then he erased the Mayor's hat.", ["hat."]),
    8: ("Good boy, Spud. Wait… Spud? SPUD, NO!", ["SPUD,", "NO!"]),
}
TITLE = "In This Town, Whatever You Draw Comes ALIVE..."
FONT = next((f for f in ["/usr/share/fonts/opentype/inter/InterDisplay-Black.otf",
                         "/usr/share/fonts/opentype/inter/InterDisplay-ExtraBold.otf",
                         "/usr/share/fonts/opentype/inter/InterDisplay-Bold.otf",
                         "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf"] if os.path.exists(f)), None)

def wrap(draw, words, font, maxw):
    lines, cur = [], []
    for w in words:
        t = " ".join(cur + [w])
        if draw.textlength(t, font=font) > maxw and cur:
            lines.append(cur); cur = [w]
        else:
            cur.append(w)
    if cur: lines.append(cur)
    return lines

def draw_words(img, text, hl, y_frac, size, reveal=1.0):
    d = ImageDraw.Draw(img)
    W, H = img.size
    font = ImageFont.truetype(FONT, size)
    words = text.split()
    shown = max(1, math.ceil(len(words) * reveal))
    lines = wrap(d, words, font, W * 0.86)
    y = H * y_frac - len(lines) * size * 1.15 / 2
    idx = 0
    for line in lines:
        lw = d.textlength(" ".join(line), font=font)
        x = (W - lw) / 2
        for w in line:
            if idx < shown:
                col = (255, 214, 64) if w in hl else (255, 255, 255)
                d.text((x, y), w, font=font, fill=col, stroke_width=max(3, size // 9), stroke_fill=(0, 0, 0))
            x += d.textlength(w + " ", font=font); idx += 1
        y += size * 1.15

def caption_frames(froot, outdir, vo_len):
    os.makedirs(outdir, exist_ok=True)
    k = 0
    for s in range(1, 9):
        files = sorted(glob.glob(os.path.join(froot, f"s{s}", "f_*.png")))
        n = len(files)
        talk = vo_len[s] * FPS
        for i, f in enumerate(files):
            img = Image.open(f).convert("RGB")
            W, H = img.size
            reveal = min(1.0, (i + 2) / max(1, talk * 0.85))   # words appear as they're spoken
            draw_words(img, *CAPS[s], 0.70, int(W * 0.075), reveal)
            if s == 1 and i < 60:
                draw_words(img, TITLE, ["ALIVE..."], 0.1, int(W * 0.062))
            if s == 8 and i > n - 22:          # Spud erases the screen
                a = min(1, (i - (n - 22)) / 14)
                img = Image.blend(img, Image.new("RGB", img.size, (255, 255, 255)), a)
            img.save(os.path.join(outdir, f"{k:05d}.png")); k += 1
    return k

# ------------------------------------------------------------------ audio
def read_wav(p):
    with wave.open(p) as w:
        sr, ch = w.getframerate(), w.getnchannels()
        a = np.frombuffer(w.readframes(w.getnframes()), dtype=np.int16).astype(np.float32) / 32768
    if ch == 2: a = a.reshape(-1, 2).mean(1)
    if sr != SR:
        a = np.interp(np.linspace(0, len(a), int(len(a) * SR / sr), endpoint=False), np.arange(len(a)), a)
    return a

def env(n, a=0.005, r=0.2):
    t = np.arange(n) / SR
    return np.minimum(1, t / a) * np.exp(-t / r)

def sfx_pop():
    n = int(SR * .18); t = np.arange(n) / SR
    return 0.6 * np.sin(2 * np.pi * (300 + 1800 * t / .18) * t) * env(n, .002, .05)

def sfx_boing():
    n = int(SR * .45); t = np.arange(n) / SR
    f = 180 + 120 * np.exp(-t * 6) * np.sin(2 * np.pi * 14 * t) + 140 * (1 - t / .45)
    return 0.45 * np.sin(2 * np.pi * np.cumsum(f) / SR) * env(n, .005, .2)

def sfx_thud(level=0.9):
    n = int(SR * .6); t = np.arange(n) / SR
    rng = np.random.default_rng(1)
    return level * (np.sin(2 * np.pi * (70 - 30 * t) * t) * env(n, .002, .18) + .25 * rng.standard_normal(n) * env(n, .001, .03))

def sfx_rumble(sec=2.4):
    n = int(SR * sec); t = np.arange(n) / SR
    rng = np.random.default_rng(2)
    noise = np.convolve(rng.standard_normal(n), np.ones(400) / 400, "same") * 6
    return 0.35 * (noise + .5 * np.sin(2 * np.pi * 45 * t)) * np.minimum(1, t / .5) * np.minimum(1, (sec - t) / .3)

def sfx_powerup():
    n = int(SR * .7); t = np.arange(n) / SR
    return 0.3 * np.sign(np.sin(2 * np.pi * (200 + 900 * t) * t)) * env(n, .01, .5) * .5

def sfx_squeak():
    n = int(SR * .25); t = np.arange(n) / SR
    return 0.3 * np.sin(2 * np.pi * (1500 + 600 * np.sin(2 * np.pi * 9 * t)) * t) * env(n, .01, .1)

def sfx_whoosh(sec=0.7):
    n = int(SR * sec); t = np.arange(n) / SR
    rng = np.random.default_rng(3)
    x = np.convolve(rng.standard_normal(n), np.ones(30) / 30, "same")
    return 0.8 * x * np.sin(np.pi * t / sec)

def pluck(freq, dur, level=0.18):
    n = int(SR * dur); p = int(SR / freq)
    rng = np.random.default_rng(int(freq))
    buf = rng.uniform(-1, 1, p); out = np.zeros(n)
    for i in range(n):
        out[i] = buf[i % p]
        buf[i % p] = 0.996 * 0.5 * (buf[i % p] + buf[(i + 1) % p])
    return level * out

def music(total, segs):
    """segs: list of (start_s, end_s, mood)."""
    out = np.zeros(total)
    happy = [261.6, 329.6, 392.0, 523.3, 392.0, 329.6, 293.7, 392.0]
    hero = [293.7, 370.0, 440.0, 587.3, 440.0, 370.0, 329.6, 440.0]
    beat = 60 / 132 / 2
    cache = {}
    for s0, s1, mood in segs:
        t = s0
        i = 0
        while t < s1 - beat:
            a = int(t * SR)
            if mood in ("happy", "hero"):
                f = (happy if mood == "happy" else hero)[i % 8]
                if f not in cache: cache[f] = pluck(f, .5)
                x = cache[f]
                out[a:a + len(x)] += x[:max(0, min(len(x), total - a))]
                if i % 4 == 0:
                    b = pluck(f / 4, .6, .2); out[a:a + len(b)] += b[:max(0, min(len(b), total - a))]
            elif mood == "tense" and i % 2 == 0:
                n = int(SR * beat * 2); tt = np.arange(n) / SR
                x = 0.12 * np.sin(2 * np.pi * (55 if (i // 4) % 2 == 0 else 58.3) * tt) * env(n, .01, .4)
                out[a:a + n] += x[:max(0, min(n, total - a))]
            t += beat; i += 1
    return out

def build_audio(vo_dir, out_wav):
    starts, t = {}, 0.0
    for s in range(1, 9):
        starts[s] = t; t += N[s] / FPS
    total = int(t * SR) + SR
    mix = np.zeros(total)
    def put(x, sec, gain=1.0):
        a = int(sec * SR); b = min(total, a + len(x)); mix[a:b] += gain * x[:b - a]
    vo_len = {}
    for s in range(1, 9):
        v = read_wav(os.path.join(vo_dir, f"vo{s}.wav")); vo_len[s] = len(v) / SR
        put(v / max(1e-6, np.abs(v).max()) * 0.9, starts[s] + 0.12, 1.0)
    F = lambda s, f: starts[s] + f / FPS
    put(sfx_pop(), F(1, 22)); put(sfx_whoosh(.6), F(1, 36), .7)
    put(sfx_pop(), F(2, 10))
    for f in range(20, N[2], 16): put(sfx_boing(), F(2, f), .6)
    put(sfx_pop(), F(3, 12)); put(sfx_boing(), F(3, 26), .5)
    put(sfx_rumble(2.4), F(4, 18)); put(sfx_powerup(), F(4, int(N[4] * .72)))
    for f in range(1, N[5], 12): put(sfx_thud(.8), F(5, f))
    put(sfx_pop(), F(6, 14)); put(sfx_squeak(), F(6, 36)); put(sfx_squeak(), F(6, 43))
    put(sfx_thud(1.0), F(6, 54)); put(sfx_thud(.7), F(6, 60))
    put(sfx_squeak(), F(7, int(N[7] * .45) - 2)); put(sfx_squeak(), F(7, int(N[7] * .7)))
    put(sfx_pop(), F(7, int(N[7] * .45) + 1), .6)
    put(sfx_squeak(), F(8, N[8] - 24), .8); put(sfx_whoosh(.8), F(8, N[8] - 20), 1.0)
    end = t
    m = music(total, [(0, starts[4], "happy"), (starts[4], starts[6], "tense"), (starts[6], starts[8] + 2.2, "hero")])
    mix += m * 0.55
    mix = mix[:int(end * SR)]
    mix /= max(1.0, np.abs(mix).max() / 0.95)
    with wave.open(out_wav, "w") as w:
        w.setnchannels(1); w.setsampwidth(2); w.setframerate(SR)
        w.writeframes((mix * 32767).astype(np.int16).tobytes())
    return vo_len

if __name__ == "__main__":
    froot, vo_dir, out = sys.argv[1:4]
    work = tempfile.mkdtemp(dir=os.path.dirname(os.path.abspath(out)))
    wav = os.path.join(work, "mix.wav")
    vo_len = build_audio(vo_dir, wav)
    if len(sys.argv) > 4 and sys.argv[4] == "--audio-only":
        print(wav); sys.exit()
    n = caption_frames(froot, os.path.join(work, "cap"), vo_len)
    subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-framerate", str(FPS), "-i", os.path.join(work, "cap", "%05d.png"),
                    "-i", wav, "-c:v", "libx264", "-pix_fmt", "yuv420p", "-crf", "18", "-preset", "slow",
                    "-c:a", "aac", "-b:a", "192k", "-shortest", "-movflags", "+faststart", out], check=True)
    import shutil; shutil.rmtree(work, ignore_errors=True)
    print(out, n, "frames")
