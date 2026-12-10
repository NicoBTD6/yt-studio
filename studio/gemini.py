"""Cliente mínimo de la API de Gemini (solo `requests`).

- `watch()` hace que Gemini vea y escuche un vídeo público de YouTube por URL
  (imagen + audio + texto en pantalla), sin descargarlo.
- Cadena de modelos con reintentos ante 429/500/503.
- Respuestas JSON forzadas y caché en disco por hash de la petición.
"""
import hashlib
import json
import re
import sys
import time

import requests

from .config import CACHE, GEMINI_BASE, GEMINI_KEY, TEXT_MODELS, VIDEO_MODELS  # noqa: F401


class GeminiError(RuntimeError):
    pass


class QuotaExhausted(GeminiError):
    pass


QUOTA_FILE = CACHE / "quota_exhausted.json"


def _quota():
    try:
        return json.loads(QUOTA_FILE.read_text())
    except (OSError, ValueError):
        return {}


def _exhausted(model):
    return _quota().get(model, 0) > time.time()


def _mark_if_daily(model, d):
    """Si el 429 es de cuota diaria, recuerda el modelo como agotado hasta su retryDelay."""
    det = d.get("error", {}).get("details", [])
    daily = any("PerDay" in (v.get("quotaId") or "") for x in det for v in x.get("violations", []))
    if not daily:
        return False
    delay = next((x["retryDelay"] for x in det if "retryDelay" in x), "3600s")
    q = _quota()
    q[model] = time.time() + float(str(delay).rstrip("s") or 3600)
    QUOTA_FILE.write_text(json.dumps(q))
    return True


def quota_status():
    now = time.time()
    return {m: round((t - now) / 3600, 1) for m, t in _quota().items() if t > now}


def _post(model, body, timeout=600):
    r = requests.post(f"{GEMINI_BASE}/models/{model}:generateContent",
                      headers={"x-goog-api-key": GEMINI_KEY}, json=body, timeout=timeout)
    return r.status_code, (r.json() if r.content else {})


def _parse_json(text):
    text = text.strip()
    m = re.search(r"```(?:json)?\s*(.*?)```", text, re.S)
    if m:
        text = m.group(1)
    try:
        return json.loads(text)
    except json.JSONDecodeError:
        s, e = text.find("{"), text.rfind("}")
        return json.loads(text[s:e + 1])


def generate(parts, models=None, as_json=True, media_res="MEDIA_RESOLUTION_LOW",
             temperature=None, cache=True, max_rounds=4, tools=None):
    """Devuelve (resultado, modelo, tokens). Resultado = dict si as_json, si no texto."""
    models = models or TEXT_MODELS
    body = {"contents": [{"role": "user", "parts": parts}], "generationConfig": {}}
    if as_json:
        body["generationConfig"]["responseMimeType"] = "application/json"
    if media_res:
        body["generationConfig"]["mediaResolution"] = media_res
    if tools:
        body["tools"] = tools
    if temperature is not None:
        body["generationConfig"]["temperature"] = temperature
    key = hashlib.sha256(json.dumps([body, as_json], sort_keys=True).encode()).hexdigest()[:24]
    cfile = CACHE / f"{key}.json"
    if cache and cfile.exists():
        c = json.loads(cfile.read_text())
        return c["result"], c["model"], 0

    last = None
    for rnd in range(max_rounds):
        live = [m for m in models if not _exhausted(m)]
        if not live:
            raise QuotaExhausted("Cuota diaria agotada en todos los modelos; se renueva a medianoche (hora del Pacífico). "
                                 "Vuelve a lanzar el mismo comando mañana: lo ya hecho está en caché.")
        for model in live:
            try:
                code, d = _post(model, body)
            except requests.RequestException as e:
                last = str(e)
                continue
            if code == 200:
                try:
                    cand = d["candidates"][0]
                    text = "".join(p.get("text", "") for p in cand["content"]["parts"] if not p.get("thought"))
                    result = _parse_json(text) if as_json else text
                    if as_json and isinstance(result, list) and len(result) == 1 and isinstance(result[0], dict):
                        result = result[0]  # a veces el modelo envuelve el objeto en una lista
                except (KeyError, IndexError, ValueError) as e:
                    last = f"{model}: respuesta no válida ({e}): {str(d)[:300]}"
                    continue
                tokens = d.get("usageMetadata", {}).get("totalTokenCount", 0)
                cfile.write_text(json.dumps({"model": model, "result": result}, ensure_ascii=False))
                return result, model, tokens
            msg = d.get("error", {}).get("message", "")[:200]
            last = f"{model}: HTTP {code} {msg}"
            if code == 429 and _mark_if_daily(model, d):
                print(f"  · {model}: cuota diaria agotada, se omite hasta que se renueve", file=sys.stderr)
                continue
            if code in (400, 403) and "API key" not in msg and "quota" not in msg.lower():
                raise GeminiError(last)  # error de la petición (p.ej. vídeo privado)
            print(f"  · {last}", file=sys.stderr)
        time.sleep(min(60, 10 * (rnd + 1)))
    raise GeminiError(last or "fallo desconocido")


def yt_part(video_id, start=None, end=None, fps=None):
    p = {"file_data": {"file_uri": f"https://www.youtube.com/watch?v={video_id}"}}
    vm = {}
    if start is not None:
        vm["start_offset"] = f"{int(start)}s"
    if end is not None:
        vm["end_offset"] = f"{int(end)}s"
    if fps:
        vm["fps"] = fps
    if vm:
        p["video_metadata"] = vm
    return p


def watch(video_id, prompt, start=None, end=None, fps=None, media_res="MEDIA_RESOLUTION_LOW"):
    return generate([yt_part(video_id, start, end, fps), {"text": prompt}],
                    models=VIDEO_MODELS, media_res=media_res)


def image_part(url, mime="image/jpeg"):
    return {"file_data": {"file_uri": url, "mime_type": mime}}
