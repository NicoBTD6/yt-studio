"""Análisis técnico local de archivos de vídeo/audio que TÚ tengas legítimamente
(tus propios vídeos, material con licencia, exportaciones de tus proyectos).
No descarga nada de YouTube.

Usa solo FFmpeg (ya instalado):
  - detección de cortes (filtro scene) -> duración de planos, cortes/min
  - loudness EBU R128 (LUFS) y rango dinámico
  - silencios (pausas de narración)
Opcional: faster-whisper (pip install faster-whisper) -> transcripción y palabras/min.
"""
import json
import re
import subprocess


def _run(args):
    return subprocess.run(args, capture_output=True, text=True).stderr


def duration(path):
    out = subprocess.run(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", path],
                         capture_output=True, text=True).stdout
    return float(out.strip() or 0)


def cuts(path, threshold=0.3):
    err = _run(["ffmpeg", "-hide_banner", "-i", path, "-vf",
                f"select='gt(scene,{threshold})',showinfo", "-an", "-f", "null", "-"])
    return [round(float(t), 2) for t in re.findall(r"pts_time:([\d.]+)", err)]


def loudness(path):
    err = _run(["ffmpeg", "-hide_banner", "-i", path, "-af", "ebur128", "-vn", "-f", "null", "-"])
    i = re.findall(r"I:\s+(-?[\d.]+) LUFS", err)
    lra = re.findall(r"LRA:\s+([\d.]+) LU", err)
    return {"lufs": float(i[-1]) if i else None, "lra": float(lra[-1]) if lra else None}


def silences(path, db_=-35, min_s=0.4):
    err = _run(["ffmpeg", "-hide_banner", "-i", path, "-af", f"silencedetect=n={db_}dB:d={min_s}", "-vn", "-f", "null", "-"])
    return [float(x) for x in re.findall(r"silence_duration: ([\d.]+)", err)]


def transcribe(path, model="small"):
    try:
        from faster_whisper import WhisperModel
    except ImportError:
        return None
    m = WhisperModel(model, device="cpu", compute_type="int8")
    segs, info = m.transcribe(path, vad_filter=True)
    segs = list(segs)
    words = sum(len(s.text.split()) for s in segs)
    return {"idioma": info.language, "palabras": words,
            "texto": " ".join(s.text.strip() for s in segs)[:20000]}


def analyze_file(path, whisper=False):
    dur = duration(path)
    c = cuts(path)
    edges = [0] + c + [dur]
    shots = [b - a for a, b in zip(edges, edges[1:]) if b > a]
    s = silences(path)
    res = {
        "archivo": path, "duracion_s": round(dur, 1), "cortes": len(c),
        "cortes_por_min": round(len(c) * 60 / dur, 1) if dur else None,
        "plano_medio_s": round(sum(shots) / len(shots), 2) if shots else None,
        "plano_mas_largo_s": round(max(shots), 1) if shots else None,
        "audio": loudness(path), "pausas": len(s),
        "pausa_media_s": round(sum(s) / len(s), 2) if s else None,
        "tiempos_corte": c[:400],
    }
    if whisper:
        t = transcribe(path)
        if t:
            t["palabras_por_min"] = round(t["palabras"] * 60 / dur) if dur else None
            res["transcripcion"] = t
    return res


if __name__ == "__main__":
    import sys
    print(json.dumps(analyze_file(sys.argv[1], "--whisper" in sys.argv), ensure_ascii=False, indent=1))
