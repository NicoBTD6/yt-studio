"""Hiperescala 02 · oído — música y efectos sintetizados (sin samples de terceros) + narración.
Salida: mezcla.wav (48 kHz estéreo, -14 LUFS). Uso: python3 mezcla.py
"""
import json, subprocess, wave
from pathlib import Path
import numpy as np

HERE = Path(__file__).parent
SR = 48000
tl = json.load(open(HERE / "timeline.json"))
SEG = {s["id"]: s for s in tl["segments"]}
S = lambda i: SEG[i]["start"]; E = lambda i: SEG[i]["end"]
DUR = tl["duration"] + 2.5
N = int(DUR * SR)
t = np.arange(N) / SR
rng = np.random.default_rng(11)


def sent(seg, frag):
    """(inicio, fin) de la frase del segmento que contiene `frag`."""
    for s in SEG[seg]["sentences"]:
        if frag.lower() in s["text"].lower():
            return s["start"], s["end"]
    raise KeyError(frag)


def env(points):
    xs, ys = zip(*points)
    return np.interp(t, xs, ys)


def lowpass(x, k):
    return np.convolve(x, np.ones(k) / k, "same")


def tone(f, dur, decay, ph=0):
    tt = np.arange(int(dur * SR)) / SR
    return np.sin(2 * np.pi * f * tt + ph) * np.exp(-tt * decay)


# ---------- MÚSICA: pad menor que se tensa con cada día ----------
day_t = [S(f"S{k}.0") for k in range(2, 8)]  # día 1..6
tension = env([(0, .55), (S("S1.0"), .3)] + [(d, .3 + .12 * i) for i, d in enumerate(day_t)] + [(S("S8.0"), .5), (S("S9.0"), .2), (DUR, .2)])
level = env([(0, 0), (1.5, .8), (S("S1.0"), .6), (S("S5.4"), .6),
             (sent("S5.4", "puño")[1], .0), (E("S5.4") - .3, .0), (S("S5.5"), .7),  # el puño: silencio
             (S("S6.2"), .6), (S("S6.2") + 3, .08), (E("S7.4"), .08),             # cámara anecoica
             (S("S8.0"), .5), (S("S8.2"), .5), (S("S8.2") + .4, 0), (E("S8.2"), 0),  # «el silencio total no existe»
             (S("S9.0"), .25), (S("S9.3"), .6), (S("S9.4"), .9), (DUR - 2.5, .9), (DUR, 0)])
pad = np.zeros(N)
chord = [(73.42, 1), (110, .7), (146.83, .5), (174.61, .4), (220, .3)]  # Re menor
for f, a in chord:
    for h in (1, 2, 3, 4):
        lfo = 1 + .3 * np.sin(2 * np.pi * (.04 + .011 * h) * t + f)
        w = a / h ** 1.4 * (tension if h > 2 else 1)
        pad += w * lfo * np.sin(2 * np.pi * f * h * (1 + .0015 * h) * t + rng.random() * 6)
# disonancia (segunda menor) que aparece con la tensión
pad += .35 * np.clip(tension - .45, 0, 1) * 2 * np.sin(2 * np.pi * 155.56 * t)
pad *= level / np.abs(pad).max()

# pulso tipo contador en los días
pulse = np.zeros(N)
for i, d in enumerate(day_t):
    end = day_t[i + 1] if i + 1 < len(day_t) else S("S8.0")
    if i >= 4:  # días 5 y 6 en la cámara: sin pulso
        continue
    bpm = 0.9 - .08 * i
    for k in np.arange(d + 2.5, min(end, d + 2.5 + 40), bpm):
        x = tone(98, .25, 18) * .6
        a = int(k * SR); pulse[a:a + len(x)] += x[:max(0, N - a)]
pulse *= env([(0, 1), (S("S5.4"), 1), (S("S5.4") + .5, 0), (S("S5.5"), 0), (S("S5.5") + 1, 1), (DUR, 1)])

# ---------- AMBIENTE: el «ruido del mundo» sube con cada día ----------
world = lowpass(rng.standard_normal(N), 12)
world_lvl = env([(0, .25), (S("S0.4"), .25), (S("S1.0"), .03)] +
                [(d, v) for d, v in zip(day_t[:4], (.05, .08, .14, .2))] +
                [(sent("S5.4", "puño")[1], .2), (sent("S5.4", "puño")[1] + .3, .02), (S("S5.5"), .2),
                 (S("S6.2"), .2), (S("S6.2") + 2.5, 0), (DUR, 0)])
# siseo térmico: aparece en el día 6 y se queda hasta el límite
hiss = rng.standard_normal(N) - lowpass(rng.standard_normal(N), 6)
hiss_lvl = env([(0, 0), (S("S7.2"), 0), (S("S7.3"), .12), (S("S8.0"), .16), (S("S8.2"), .2), (E("S8.2"), .2), (S("S9.0"), .03), (S("S9.4"), 0), (DUR, 0)])
amb = world * world_lvl + hiss * hiss_lvl

# ---------- EFECTOS ----------
fx = np.zeros(N)


def add(at, sig, g=1.0):
    i = int(at * SR)
    if i >= N:
        return
    j = min(N, i + len(sig)); fx[i:j] += g * sig[:j - i]


def tick(heavy=1.0):
    n = int(.12 * SR); tt = np.arange(n) / SR
    return (rng.standard_normal(n) * np.exp(-tt * 90) * .5 + tone(1800, .12, 60) * .3 + heavy * tone(90, .12, 25)) * .8


def heartbeat():
    def thump(f):
        tt = np.arange(int(.22 * SR)) / SR
        return np.sin(2 * np.pi * f * tt * (1 - .8 * tt)) * np.exp(-tt * 22)
    x = np.zeros(int(.9 * SR)); a = thump(55); b = thump(48) * .7
    x[:len(a)] += a; x[int(.28 * SR):int(.28 * SR) + len(b)] += b
    return x


def hum(dur, f=100):
    tt = np.arange(int(dur * SR)) / SR
    e = np.minimum(1, np.minimum(tt / .4, (dur - tt) / .4))
    return (np.sin(2 * np.pi * f * tt) + .4 * np.sin(2 * np.pi * 2 * f * tt) + .2 * np.sin(2 * np.pi * 3 * f * tt)) * e * .3


def whoosh(dur=1.2, up=True):
    n = int(dur * SR); x = lowpass(rng.standard_normal(n), 25)
    e = np.linspace(0, 1, n) ** 2 if up else np.sin(np.linspace(0, np.pi, n)) ** 2
    return x * e * 1.5


def slam():
    tt = np.arange(int(1.6 * SR)) / SR
    boom = np.sin(2 * np.pi * 45 * tt * (1 - .25 * tt)) * np.exp(-tt * 4)
    crack = rng.standard_normal(len(tt)) * np.exp(-tt * 30) * .4
    ring = tone(587.3, 1.6, 2.5) * .15 + tone(880, 1.6, 3) * .1
    return boom + crack + ring


def car(dur=2.5):
    n = int(dur * SR); tt = np.arange(n) / SR
    x = lowpass(rng.standard_normal(n), 40) * 2 + .3 * np.sin(2 * np.pi * (70 + 25 * tt) * tt)
    return x * np.sin(np.linspace(0, np.pi, n)) ** 3


def gas(dur=2.5):
    n = int(dur * SR); x = rng.standard_normal(n) - lowpass(rng.standard_normal(n), 3)
    return x * np.minimum(1, np.linspace(0, 6, n)) * np.minimum(1, np.linspace(6, 0, n)) * .25


def knock():
    return tone(140, .18, 30) + rng.standard_normal(int(.18 * SR)) * np.exp(-np.arange(int(.18 * SR)) / SR * 70) * .3


def tongue_click():
    n = int(.03 * SR); tt = np.arange(n) / SR
    return (rng.standard_normal(n) * .6 + np.sin(2 * np.pi * 2400 * tt)) * np.exp(-tt * 250)


def pop():
    return tone(1320, .25, 14) * .5 + tone(1760, .25, 18) * .3


# gancho: el reloj como martillazos + nevera + corazón
a, _ = sent("S0.0", "hay un reloj")
for k in np.arange(a, S("S0.2") + 2, 1.0):
    add(k, tick(1.0 if k < S("S0.1") + 3 else .5), .9 if k < S("S0.1") else .45)
add(sent("S0.1", "nevera")[0], hum(9, 100), .35)
b, _ = sent("S0.1", "golpe sordo")
for k in np.arange(b + 1, S("S0.4"), 1.05):
    add(k, heartbeat(), .9)
add(S("S0.4") + .3, whoosh(1.5, False), .5)

# subidas de nivel
for d in day_t:
    add(d - 1.0, whoosh(1.0), .6)
    add(d, slam(), .9)

# día 1: nevera molesta
add(sent("S2.2", "nevera")[0], hum(5, 100), .3)
# día 3: tráfico, coche en la esquina, fuga de gas, vídeo viral
tr = lowpass(rng.standard_normal(int(14 * SR)), 60) * 2.5
tr *= np.minimum(1, np.minimum(np.linspace(0, 7, len(tr)), np.linspace(7, 0, len(tr))))
add(S("S4.1"), tr, .5)
add(sent("S4.2", "esquina")[0], car(), .9)
add(sent("S4.2", "fuga")[0] + .5, gas(3), .8)
add(S("S4.3") + .2, pop(), .7)
add(sent("S4.3", "viral")[0], pop(), .7)
# día 4: corazón de otro (más rápido), el puño, golpes bajo los escombros
c, _ = sent("S5.2", "corazón")
for k in np.arange(c, c + 6, .62):
    add(k, heartbeat(), .55)
p0, p1 = sent("S5.4", "puño")
add(p1 - .2, slam() * .5, .6)
for k in (p1 + 1.2, p1 + 1.55, p1 + 2.6):
    if k < E("S5.4"):
        add(k, knock(), .35)
add(S("S5.5") + .4, pop(), .5)
# día 5: la cámara anecoica se traga el sonido; tu propio cuerpo
add(S("S6.2") + .2, whoosh(2.5, False), .4)
for k in np.arange(S("S6.3") + 2, E("S6.4"), 1.0):
    add(k, heartbeat(), .8)
# final: chasquido de lengua + ecos que vuelven
k0, _ = sent("S9.0", "chasqueas")
for i, (dt, g) in enumerate([(0, 1), (.09, .45), (.15, .32), (.24, .22), (.38, .12)]):
    add(k0 + 2.0 + dt, tongue_click(), g)
for i in range(3):
    add(S("S9.1") + .2 + i * .9, tongue_click(), .7)
    for dt, g in [(.07, .35), (.13, .22), (.21, .12)]:
        add(S("S9.1") + .2 + i * .9 + dt, tongue_click(), g)
add(S("S9.5") - .2, slam() * .6, .7)

music = pad * .16 + pulse * .05 + amb * .25 + fx * .45

# ---------- NARRACIÓN + ducking ----------
with wave.open(str(HERE / "narracion.wav")) as w:
    sr = w.getframerate(); ch = w.getnchannels()
    v = np.frombuffer(w.readframes(w.getnframes()), np.int16).astype(np.float32) / 32768
if ch == 2:
    v = v.reshape(-1, 2).mean(1)
assert sr == SR, sr
v = np.pad(v, (0, max(0, N - len(v))))[:N]
voice_env = lowpass(np.abs(v), 4800)
duck = 1 - .5 * np.clip(voice_env * 12, 0, 1)
L = v + music * duck
R = v + music * duck * .95 + np.roll(music, 300) * .05
st = np.stack([L, R], 1)
st /= np.abs(st).max() / .9
raw = HERE / "mezcla_raw.wav"
with wave.open(str(raw), "wb") as w:
    w.setnchannels(2); w.setsampwidth(2); w.setframerate(SR); w.writeframes((st * 32767).astype(np.int16).tobytes())
subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-i", str(raw), "-af", "loudnorm=I=-14:TP=-1.5:LRA=11", "-ar", "48000", str(HERE / "mezcla.wav")], check=True)
raw.unlink()
print("ok", round(DUR, 1), "s")
