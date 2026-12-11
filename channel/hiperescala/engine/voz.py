"""Narración de un episodio a partir de su guion.md, con TTS local y abierto.

Motores:
  kokoro      Kokoro-82M (Apache-2.0). Voces: em_alex, em_santa, ef_dora.
  chatterbox  Chatterbox Multilingual (MIT). Se puede clonar el timbre de un audio de referencia
              (--ref archivo.wav), por ejemplo una grabación tuya de unos 10 s.
  piper       Piper (voces CC0/MIT). Necesita --model voz.onnx.

Uso: python voz.py <carpeta_proyecto> --engine chatterbox [--ref ref.wav] [--voice em_alex]
Salida en <proyecto>/video/: narracion.wav, timeline.json, subtitulos.srt
Cada párrafo se guarda en caché (video/audio/<hash>.wav), así que al cambiar una frase solo se regenera esa frase.
"""
import argparse, hashlib, json, re, wave
from pathlib import Path
import numpy as np

SR = 48000
LEAD_IN, GAP_SENT, GAP_PARA, GAP_SECTION, STAGE_PAUSE = 1.2, 0.18, 0.55, 1.4, 2.5

UNI = "cero uno dos tres cuatro cinco seis siete ocho nueve diez once doce trece catorce quince dieciséis diecisiete dieciocho diecinueve veinte veintiuno veintidós veintitrés veinticuatro veinticinco veintiséis veintisiete veintiocho veintinueve".split()
DEC = {3: "treinta", 4: "cuarenta", 5: "cincuenta", 6: "sesenta", 7: "setenta", 8: "ochenta", 9: "noventa"}
CEN = {1: "ciento", 2: "doscientos", 3: "trescientos", 4: "cuatrocientos", 5: "quinientos", 6: "seiscientos", 7: "setecientos", 8: "ochocientos", 9: "novecientos"}


def num_es(n: int) -> str:
    if n < 30: return UNI[n]
    if n < 100:
        d, u = divmod(n, 10); return DEC[d] + ("" if u == 0 else " y " + UNI[u])
    if n < 1000:
        if n == 100: return "cien"
        c, r = divmod(n, 100); return CEN[c] + ("" if r == 0 else " " + num_es(r))
    if n < 1_000_000:
        m, r = divmod(n, 1000)
        head = "mil" if m == 1 else num_es(m).replace("veintiuno", "veintiún").replace("uno", "un") + " mil"
        return head + ("" if r == 0 else " " + num_es(r))
    m, r = divmod(n, 1_000_000)
    head = "un millón" if m == 1 else num_es(m).replace("uno", "un") + " millones"
    return head + ("" if r == 0 else " " + num_es(r))


def tts_text(t: str) -> str:
    t = t.replace("⚑", "").replace("*", "").replace("…", "...")
    t = re.sub(r"(\d+),(\d+)", lambda m: num_es(int(m[1])) + " coma " + num_es(int(m[2])), t)
    t = re.sub(r"\d{1,3}(?:\.\d{3})+|\d+", lambda m: num_es(int(m[0].replace(".", ""))), t)
    t = t.replace(" %", " por ciento").replace("×", "por ")
    t = re.sub(r"\s+([.,;:])", r"\1", t)
    return re.sub(r"\s+", " ", t).strip()


def display_text(t: str) -> str:
    t = re.sub(r"\s+", " ", t.replace("⚑", "").replace("*", "")).strip()
    return re.sub(r"\s+([.,;:])", r"\1", t)


def parse(guion: Path):
    secs = re.split(r"\n## ", guion.read_text())[1:]
    return [[l[2:].strip() for l in s.split("\n") if l.startswith("> ") and l[2:].strip()] for s in secs]


def sentences(p):
    return [s for s in re.split(r"(?<=[.?!…])\s+", p) if s.strip()]


def resample(a, sr):
    if sr == SR: return a.astype(np.float32)
    n = int(len(a) * SR / sr)
    return np.interp(np.linspace(0, len(a) - 1, n), np.arange(len(a)), a).astype(np.float32)


def trim(a, thr=0.01):
    idx = np.where(np.abs(a) > thr)[0]
    if len(idx) == 0: return a
    return a[max(0, idx[0] - int(.03 * SR)): idx[-1] + int(.08 * SR)]


class Engine:
    def __init__(self, a):
        self.kind = a.engine
        if a.engine == "kokoro":
            from kokoro import KPipeline
            self.p = KPipeline(lang_code="e", repo_id="hexgrad/Kokoro-82M"); self.voice = a.voice or "em_alex"; self.speed = a.speed
            self.tag = f"kokoro-{self.voice}-{self.speed}"
        elif a.engine == "chatterbox":
            import torch
            torch.set_num_threads(4); torch.manual_seed(1234)
            from chatterbox.mtl_tts import ChatterboxMultilingualTTS
            self.m = ChatterboxMultilingualTTS.from_pretrained(device="cpu")
            self.kw = dict(language_id="es", exaggeration=a.exaggeration, cfg_weight=a.cfg)
            if a.ref: self.kw["audio_prompt_path"] = a.ref
            ref_h = hashlib.md5(open(a.ref, "rb").read()).hexdigest()[:8] if a.ref else "def"
            self.tag = f"cb-{ref_h}-{a.exaggeration}-{a.cfg}"
        else:
            from piper import PiperVoice, SynthesisConfig
            self.v = PiperVoice.load(a.model); self.cfg = SynthesisConfig(length_scale=1.12)
            self.tag = "piper-" + Path(a.model).stem

    def say(self, text):
        if self.kind == "kokoro":
            a = np.concatenate([r.audio.numpy() for r in self.p(text, voice=self.voice, speed=self.speed)])
            return resample(a, 24000)
        if self.kind == "chatterbox":
            import torch
            torch.manual_seed(abs(hash(text)) % 2**31)
            w = self.m.generate(text, **self.kw)
            return resample(w.squeeze(0).numpy(), self.m.sr)
        import io
        buf = io.BytesIO()
        with wave.open(buf, "wb") as w: self.v.synthesize_wav(text, w, syn_config=self.cfg)
        buf.seek(0)
        with wave.open(buf) as w:
            sr = w.getframerate(); a = np.frombuffer(w.readframes(w.getnframes()), np.int16).astype(np.float32) / 32768
        return resample(a, sr)


def read_wav(p):
    with wave.open(str(p)) as w: return np.frombuffer(w.readframes(w.getnframes()), np.int16).astype(np.float32) / 32768


def write_wav(p, a, ch=1):
    with wave.open(str(p), "wb") as w:
        w.setnchannels(ch); w.setsampwidth(2); w.setframerate(SR); w.writeframes((np.clip(a, -1, 1) * 32767).astype(np.int16).tobytes())


def srt_time(s):
    h, r = divmod(s, 3600); m, r = divmod(r, 60)
    return f"{int(h):02}:{int(m):02}:{int(r):02},{int((r % 1) * 1000):03}"


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("project"); ap.add_argument("--engine", default="chatterbox")
    ap.add_argument("--voice"); ap.add_argument("--ref"); ap.add_argument("--model")
    ap.add_argument("--speed", type=float, default=0.95)
    ap.add_argument("--exaggeration", type=float, default=0.55); ap.add_argument("--cfg", type=float, default=0.45)
    a = ap.parse_args()
    proj = Path(a.project); out = proj / "video"; cache = out / "audio"; cache.mkdir(parents=True, exist_ok=True)
    eng = Engine(a)
    t = LEAD_IN; segs, chunks = [], []
    for si, paras in enumerate(parse(proj / "guion.md")):
        if si: t += GAP_SECTION - GAP_PARA
        for pi, p in enumerate(paras):
            sid = f"S{si}.{pi}"
            if p.startswith("*(") or p.startswith("("):
                segs.append({"id": sid, "start": round(t, 3), "end": round(t + STAGE_PAUSE, 3), "text": "", "stage": display_text(p)})
                t += STAGE_PAUSE + GAP_PARA; continue
            st0 = t; sents = []
            for s in sentences(p):
                txt = tts_text(s)
                f = cache / (hashlib.md5((eng.tag + txt).encode()).hexdigest()[:16] + ".wav")
                if not f.exists():
                    write_wav(f, trim(eng.say(txt))); print("·", sid, s[:60], flush=True)
                au = read_wav(f); chunks.append((t, au))
                sents.append({"text": display_text(s), "start": round(t, 3), "end": round(t + len(au) / SR, 3)})
                t += len(au) / SR + GAP_SENT
            t -= GAP_SENT
            segs.append({"id": sid, "start": round(st0, 3), "end": round(t, 3), "text": display_text(p), "sentences": sents})
            t += GAP_PARA
    total = t + 5.0
    track = np.zeros(int(total * SR), np.float32)
    for st, au in chunks:
        i = int(st * SR); track[i:i + len(au)] += au
    track = track / (np.abs(track).max() or 1) * 0.89
    write_wav(out / "narracion.wav", track)
    json.dump({"duration": round(total, 3), "engine": eng.tag, "segments": segs}, open(out / "timeline.json", "w"), ensure_ascii=False, indent=1)
    lines, k = [], 1
    for s in segs:
        for x in s.get("sentences", []):
            lines.append(f"{k}\n{srt_time(x['start'])} --> {srt_time(x['end'])}\n{x['text']}\n"); k += 1
    (out / "subtitulos.srt").write_text("\n".join(lines))
    print(f"{len(segs)} segmentos · {total / 60:.2f} min · {eng.tag}")


if __name__ == "__main__":
    main()
