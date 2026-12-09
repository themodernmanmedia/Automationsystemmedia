"""Assemble EP4: captions + title + PART 2 card on the frames, narration/SFX/music mix, MP4.

python assemble4.py <frames_root> <vo_dir> <out.mp4> [--audio-only]
frames_root/s1..s9/f_####.png (from ep4.py), vo_dir/vo1..vo9.wav
"""
import os, sys, glob, subprocess, tempfile
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "..", "..", "ep3-draw-town", "blender"))
import numpy as np
from PIL import Image
from assemble import (draw_words, read_wav, env, sfx_pop, sfx_boing, sfx_thud, sfx_rumble, sfx_powerup,
                      sfx_squeak, sfx_whoosh, music, FPS, SR)
import wave

SECONDS = {1: 4.2, 2: 4.2, 3: 4.4, 4: 4.6, 5: 3.4, 6: 3.6, 7: 3.8, 8: 4.6, 9: 4.6}
SHOTS = range(1, 10)
N = {k: round(v * FPS) for k, v in SECONDS.items()}
CAPS = {
    1: ("Everyone in this town is born with a power number. Mine… fell over.", ["fell", "over."]),
    2: ("Normal kids get 12. 47. The Mayor got 500.", ["12.", "47.", "500."]),
    3: ("And Brick? Brick got 9,000. And he never let me forget it.", ["9,000."]),
    4: ("Everyone called me \"Sideways.\" Even my dog Spud never got a number.", ["\"Sideways.\"", "Spud"]),
    5: ("Then one day… the sky turned RED.", ["RED."]),
    6: ("Brick's number dropped to 3. He ran first.", ["3."]),
    7: ("Everyone ran. I didn't. I just… put my hand up.", ["hand", "up."]),
    8: ("Turns out my 8 never fell over. It was INFINITY.", ["INFINITY."]),
    9: ("Then Spud's number finally showed up. Infinity… plus ONE?!", ["plus", "ONE?!"]),
}
TITLE = ("Everyone Is Born With a POWER NUMBER...", ["POWER", "NUMBER..."])

def caption_frames(froot, outdir, vo_len):
    os.makedirs(outdir, exist_ok=True)
    k = 0
    for s in SHOTS:
        files = sorted(glob.glob(os.path.join(froot, f"s{s}", "f_*.png")))
        n = len(files); talk = vo_len[s] * FPS
        for i, f in enumerate(files):
            img = Image.open(f).convert("RGB"); W = img.size[0]
            reveal = min(1.0, (i + 2) / max(1, talk * 0.85))
            draw_words(img, *CAPS[s], 0.74, int(W * 0.072), reveal)
            if s == 1 and i < 70:
                draw_words(img, *TITLE, 0.08, int(W * 0.064))
            if s == 9 and i > n - 30:
                draw_words(img, "PART 2?", ["PART", "2?"], 0.12, int(W * 0.13))
            img.save(os.path.join(outdir, f"{k:05d}.png")); k += 1
    return k

def sfx_wahwah():
    """Sad trombone: four falling notes."""
    out = []
    for f0, d in ((311, .28), (294, .28), (277, .28), (262, .8)):
        n = int(SR * d); t = np.arange(n) / SR
        f = f0 * (1 + (0.02 * np.sin(2 * np.pi * 6 * t) if d > .5 else 0))
        x = np.sin(2 * np.pi * np.cumsum(f) / SR); x = np.sign(x) * np.abs(x) ** .6
        out.append(0.22 * x * np.minimum(1, t / .02) * np.minimum(1, (d - t) / .06))
    return np.concatenate(out)

def sfx_deflate():
    n = int(SR * .8); t = np.arange(n) / SR
    f = 900 * np.exp(-t * 3) + 120
    return 0.28 * np.sin(2 * np.pi * np.cumsum(f) / SR) * np.minimum(1, (0.8 - t) / .1)

def sfx_boom():
    n = int(SR * 2.2); t = np.arange(n) / SR
    rng = np.random.default_rng(7)
    noise = np.convolve(rng.standard_normal(n), np.ones(60) / 60, "same") * 4
    return 0.9 * (noise * np.exp(-t / .5) + np.sin(2 * np.pi * (60 - 20 * t) * t) * np.exp(-t / .7))

def sfx_sparkle():
    out = np.zeros(int(SR * .9))
    for i, f in enumerate((1568, 1976, 2349, 3136, 2637)):
        n = int(SR * .35); t = np.arange(n) / SR; a = int(i * SR * .1)
        out[a:a + n] += 0.12 * np.sin(2 * np.pi * f * t) * np.exp(-t / .12)
    return out

def build_audio(vo_dir, out_wav):
    starts, t = {}, 0.0
    for s in SHOTS:
        starts[s] = t; t += N[s] / FPS
    total = int(t * SR) + SR
    mix = np.zeros(total)
    def put(x, sec, gain=1.0):
        a = int(sec * SR); b = min(total, a + len(x)); mix[a:b] += gain * x[:b - a]
    vo_len = {}
    for s in SHOTS:
        v = read_wav(os.path.join(vo_dir, f"vo{s}.wav")); vo_len[s] = len(v) / SR
        put(v / max(1e-6, np.abs(v).max()) * 0.9, starts[s] + 0.12)
    F = lambda s, f: starts[s] + f / FPS
    put(sfx_boing(), F(1, 58), .7); put(sfx_wahwah(), F(1, 70), .9)
    for f in (24, 44): put(sfx_pop(), F(2, f))
    put(sfx_powerup(), F(2, 72), .6)
    put(sfx_powerup(), F(3, 38)); put(sfx_whoosh(.4), F(3, 78), .6); put(sfx_thud(.9), F(3, 90))
    put(sfx_pop(), F(4, 66), .7); put(sfx_squeak(), F(4, 78), .5)
    put(sfx_rumble(3.4), F(5, 10), .9); put(sfx_whoosh(1.2), F(5, 30), .7)
    put(sfx_deflate(), F(6, 22)); put(sfx_pop(), F(6, 33), .5); put(sfx_whoosh(.5), F(6, 52), .7)
    put(sfx_rumble(3.8), F(7, 1), 1.0); put(sfx_powerup(), F(7, 52), .5)
    put(sfx_thud(1.0), F(8, 22)); put(sfx_rumble(1.2), F(8, 22), .8); put(sfx_boom(), F(8, 50))
    put(sfx_powerup(), F(8, 54), .7); put(sfx_sparkle(), F(8, 56))
    put(sfx_pop(), F(9, 40)); put(sfx_sparkle(), F(9, 42)); put(sfx_boing(), F(9, 64), .7)
    end = t
    m = music(total, [(0, starts[5], "happy"), (starts[5], starts[8] + 2.0, "tense"), (starts[8] + 2.2, end, "hero")])
    mix += m * 0.5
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
