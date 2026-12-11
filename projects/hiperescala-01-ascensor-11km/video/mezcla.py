"""Música ambiental + efectos sintetizados (sin samples de terceros) y mezcla con la narración.
Salida: mezcla.wav (48 kHz estéreo, normalizado a -14 LUFS con ffmpeg).
"""
import json, subprocess, wave
from pathlib import Path
import numpy as np

HERE = Path(__file__).parent
SR = 48000
tl = json.load(open(HERE / "timeline.json"))
SEG = {s["id"]: s for s in tl["segments"]}
S = lambda i: SEG[i]["start"]; E = lambda i: SEG[i]["end"]
DUR = tl["duration"]
N = int(DUR * SR)
t = np.arange(N) / SR
rng = np.random.default_rng(7)


def env_lin(points):
    xs, ys = zip(*points)
    return np.interp(t, xs, ys)


# --- pad grave que se oscurece con la profundidad ---
bright = env_lin([(0, 1), (S("S1.0"), 1), (S("S3.0"), .45), (S("S5.0"), .3), (S("S9.0"), .15), (DUR, .15)])
level = env_lin([(0, 0), (2, .9), (S("S3.2"), .9), (S("S3.2") + 1.5, .15), (S("S3.4") + 1, .9), (E("S9.4"), .9), (S("S9.5"), .35), (E("S9.6"), .35), (S("S10.0"), .9), (DUR - 3, .9), (DUR, 0)])
pad = np.zeros(N)
for f, a in [(55, 1), (82.41, .7), (110, .55), (130.81, .35), (164.81, .3)]:
    for h in (1, 2, 3):
        lfo = 1 + .25 * np.sin(2 * np.pi * (.05 + .013 * h) * t + f)
        w = a / h ** 1.5 * (bright if h > 1 else 1)
        pad += w * lfo * np.sin(2 * np.pi * f * h * t + rng.random() * 6)
pad *= level / np.abs(pad).max()

# pulso suave (ritmo de "contador") mientras el ascensor se mueve
pulse = np.zeros(N)
moving = [(S("S1.0"), E("S2.2")), (S("S3.6"), E("S4.2")), (S("S5.3"), E("S6.3")), (S("S8.0"), S("S9.0") + 2)]
for a, b in moving:
    for k in np.arange(a, b, 0.75):
        i = int(k * SR); n = int(.18 * SR)
        if i + n < N:
            tt = np.arange(n) / SR
            pulse[i:i + n] += np.sin(2 * np.pi * 220 * tt) * np.exp(-tt * 30) * .5

# --- efectos ---
fx = np.zeros(N)
def add(at, sig):
    i = int(at * SR); j = min(N, i + len(sig)); fx[i:j] += sig[:j - i]
def ding():
    tt = np.arange(int(1.6 * SR)) / SR
    return (np.sin(2 * np.pi * 880 * tt) * np.exp(-tt * 3) + .7 * np.sin(2 * np.pi * 659.3 * np.clip(tt - .25, 0, None)) * np.exp(-np.clip(tt - .25, 0, None) * 3) * (tt > .25)) * .35
def thud(dur=1.8, f=48):
    tt = np.arange(int(dur * SR)) / SR
    return np.sin(2 * np.pi * f * tt * (1 - .3 * tt)) * np.exp(-tt * 3.5) * 1.0
def whoosh(dur=1.5):
    n = int(dur * SR); x = rng.standard_normal(n)
    x = np.convolve(x, np.ones(40) / 40, "same")
    e = np.sin(np.linspace(0, np.pi, n)) ** 2
    return x * e * 1.2
def click():
    tt = np.arange(int(.08 * SR)) / SR
    return rng.standard_normal(len(tt)) * np.exp(-tt * 80) * .4

add(S("S0.4") + 1.2, thud(1.0, 70) * .6)        # puertas
add(S("S1.0") - .2, whoosh(1.8))                  # entrada al agua
for sid in ("S2.3", "S5.0", "S7.0"):
    add(S(sid) + .3, ding())                      # paradas
add(E("S3.0") - .3, click())                      # luces fuera
add(S("S9.0") + 1.9, thud(2.2, 40))               # contacto con el fondo
add(S("S9.0") + .2, ding())

music = pad * .16 + pulse * .05 + fx * .5

# narración
with wave.open(str(HERE / "narracion.wav")) as w:
    v = np.frombuffer(w.readframes(w.getnframes()), np.int16).astype(np.float32) / 32768
v = np.pad(v, (0, max(0, N - len(v))))[:N]
# ducking ligero: baja la música cuando hay voz
voice_env = np.convolve(np.abs(v), np.ones(4800) / 4800, "same")
duck = 1 - .45 * np.clip(voice_env * 12, 0, 1)
L = v + music * duck
R = v + music * duck * .96 + np.roll(music, 240) * .04
st = np.stack([L, R], 1)
st /= np.abs(st).max() / .9
raw = HERE / "mezcla_raw.wav"
with wave.open(str(raw), "wb") as w:
    w.setnchannels(2); w.setsampwidth(2); w.setframerate(SR); w.writeframes((st * 32767).astype(np.int16).tobytes())
subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-i", str(raw), "-af", "loudnorm=I=-14:TP=-1.5:LRA=11", "-ar", "48000", str(HERE / "mezcla.wav")], check=True)
raw.unlink()
print("ok", round(DUR, 1), "s")
