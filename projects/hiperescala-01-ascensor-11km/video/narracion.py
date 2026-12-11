"""Genera la narración del episodio con Piper (TTS local) a partir de guion.md.

Salida: audio/Sx.y.wav, narracion.wav, timeline.json, subtitulos.srt
Uso: python3 narracion.py /ruta/voz.onnx
"""
import json, re, sys, wave
from pathlib import Path
import numpy as np
from piper import PiperVoice, SynthesisConfig

HERE = Path(__file__).parent
GUION = HERE.parent / "guion.md"
SR_OUT = 48000
LEAD_IN = 1.5          # s antes de la primera frase
GAP_PARA = 0.6        # s entre párrafos
GAP_SECTION = 1.8      # s entre secciones
STAGE_PAUSE = 3.0      # s para acotaciones tipo *(pausa ...)*

UNI = "cero uno dos tres cuatro cinco seis siete ocho nueve diez once doce trece catorce quince dieciséis diecisiete dieciocho diecinueve veinte veintiuno veintidós veintitrés veinticuatro veinticinco veintiséis veintisiete veintiocho veintinueve".split()
DEC = {3: "treinta", 4: "cuarenta", 5: "cincuenta", 6: "sesenta", 7: "setenta", 8: "ochenta", 9: "noventa"}
CEN = {1: "ciento", 2: "doscientos", 3: "trescientos", 4: "cuatrocientos", 5: "quinientos", 6: "seiscientos", 7: "setecientos", 8: "ochocientos", 9: "novecientos"}


def num_es(n: int) -> str:
    if n < 30:
        return UNI[n]
    if n < 100:
        d, u = divmod(n, 10)
        return DEC[d] + ("" if u == 0 else " y " + UNI[u])
    if n < 1000:
        c, r = divmod(n, 100)
        if n == 100:
            return "cien"
        return CEN[c] + ("" if r == 0 else " " + num_es(r))
    if n < 1_000_000:
        m, r = divmod(n, 1000)
        head = "mil" if m == 1 else num_es(m).replace("uno", "un") + " mil"
        return head + ("" if r == 0 else " " + num_es(r))
    raise ValueError(n)


def tts_text(t: str) -> str:
    t = t.replace("⚑", "").replace("*", "")
    t = t.replace("Boeing 747", "Boeing siete cuatro siete")
    t = re.sub(r"(\d+),(\d+)", lambda m: num_es(int(m[1])) + " coma " + num_es(int(m[2])), t)
    t = re.sub(r"\d{1,3}(?:\.\d{3})+|\d+", lambda m: num_es(int(m[0].replace(".", ""))), t)
    t = t.replace(" %", " por ciento").replace("%", " por ciento")
    t = re.sub(r"\buno por ciento", "uno por ciento", t)
    t = re.sub(r"\s+([.,;:])", r"\1", t)
    return re.sub(r"\s+", " ", t).strip()


def display_text(t: str) -> str:
    t = re.sub(r"\s+", " ", t.replace("⚑", "").replace("*", "")).strip()
    return re.sub(r"\s+([.,;:])", r"\1", t)


def parse():
    secs = re.split(r"\n## ", GUION.read_text())[1:]
    out = []
    for i, sec in enumerate(secs):
        paras = [l[2:].strip() for l in sec.split("\n") if l.startswith("> ") and l[2:].strip()]
        out.append(paras)
    return out


def synth(voice, text, cfg):
    import io
    buf = io.BytesIO()
    with wave.open(buf, "wb") as w:
        voice.synthesize_wav(text, w, syn_config=cfg)
    buf.seek(0)
    with wave.open(buf, "rb") as w:
        sr = w.getframerate()
        a = np.frombuffer(w.readframes(w.getnframes()), dtype=np.int16).astype(np.float32) / 32768
    # re-muestreo lineal a 48 kHz
    n = int(len(a) * SR_OUT / sr)
    a = np.interp(np.linspace(0, len(a) - 1, n), np.arange(len(a)), a)
    return a.astype(np.float32)


def srt_time(s):
    h, r = divmod(s, 3600); m, r = divmod(r, 60)
    return f"{int(h):02}:{int(m):02}:{int(r):02},{int((r % 1) * 1000):03}"


def main(model):
    voice = PiperVoice.load(model)
    cfg = SynthesisConfig(length_scale=1.17, noise_scale=0.6, noise_w_scale=0.8)
    (HERE / "audio").mkdir(exist_ok=True)
    t = LEAD_IN
    segs, chunks = [], []
    for si, paras in enumerate(parse()):
        if si:
            t += GAP_SECTION - GAP_PARA
        for pi, p in enumerate(paras):
            sid = f"S{si}.{pi}"
            if p.startswith("*(") or p.startswith("("):
                segs.append({"id": sid, "start": round(t, 3), "end": round(t + STAGE_PAUSE, 3), "text": "", "stage": display_text(p)})
                t += STAGE_PAUSE + GAP_PARA
                continue
            a = synth(voice, tts_text(p), cfg)
            dur = len(a) / SR_OUT
            chunks.append((t, a))
            segs.append({"id": sid, "start": round(t, 3), "end": round(t + dur, 3), "text": display_text(p)})
            t += dur + GAP_PARA
    total = t + 6.0  # cola para el cierre
    track = np.zeros(int(total * SR_OUT), dtype=np.float32)
    for st, a in chunks:
        i = int(st * SR_OUT); track[i:i + len(a)] += a
    pk = np.abs(track).max() or 1
    track = track / pk * 0.89
    with wave.open(str(HERE / "narracion.wav"), "wb") as w:
        w.setnchannels(1); w.setsampwidth(2); w.setframerate(SR_OUT)
        w.writeframes((track * 32767).astype(np.int16).tobytes())
    json.dump({"duration": round(total, 3), "segments": segs}, open(HERE / "timeline.json", "w"), ensure_ascii=False, indent=1)
    # subtítulos: una línea por frase, tiempo proporcional a caracteres
    lines, k = [], 1
    for s in segs:
        if not s["text"]:
            continue
        sents = [x for x in re.split(r"(?<=[.?!])\s+", s["text"]) if x]
        L = sum(len(x) for x in sents); c = s["start"]
        for x in sents:
            d = (s["end"] - s["start"]) * len(x) / L
            lines.append(f"{k}\n{srt_time(c)} --> {srt_time(c + d)}\n{x}\n"); k += 1; c += d
    (HERE / "subtitulos.srt").write_text("\n".join(lines))
    print(f"{len(segs)} segmentos, {total / 60:.2f} min")


if __name__ == "__main__":
    main(sys.argv[1])
