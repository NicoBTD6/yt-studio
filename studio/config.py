"""Configuración central. Todo se puede sobreescribir con variables de entorno."""
import os
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
DATA = ROOT / "data"
DB_PATH = Path(os.environ.get("STUDIO_DB", DATA / "studio.db"))
REPORTS = DATA / "reports"
RAW = DATA / "raw"
CACHE = DATA / "cache"
PROJECTS = ROOT / "projects"

# Gemini: la clave la inyecta el proxy del entorno (cabecera x-goog-api-key).
# Fuera de este entorno, exporta GEMINI_API_KEY.
GEMINI_KEY = os.environ.get("GEMINI_API_KEY", "dummy")
GEMINI_BASE = "https://generativelanguage.googleapis.com/v1beta"
# Cadena de modelos: si uno falla por saturación/cuota se prueba el siguiente.
VIDEO_MODELS = os.environ.get(
    "STUDIO_VIDEO_MODELS", "gemini-3.5-flash,gemini-3.6-flash,gemini-3-flash-preview,gemini-3.7-flash,gemini-3.8-flash,gemini-flash-latest,gemini-3.5-flash-lite,gemini-flash-lite-latest,gemini-3.1-flash-lite,gemini-3.1-flash-lite-preview"
).split(",")
TEXT_MODELS = os.environ.get(
    "STUDIO_TEXT_MODELS", "gemini-3.5-flash,gemini-3.6-flash,gemini-3-flash-preview,gemini-3.7-flash,gemini-3.8-flash,gemini-flash-latest,gemini-3.5-flash-lite,gemini-flash-lite-latest,gemini-3.1-flash-lite,gemini-3.1-flash-lite-preview"
).split(",")

# YouTube Data API v3 (opcional, gratis 10k unidades/día).
YT_KEY = os.environ.get("YOUTUBE_API_KEY", "")
YT_BASE = "https://www.googleapis.com/youtube/v3"

for p in (DATA, REPORTS, RAW, CACHE, PROJECTS):
    p.mkdir(parents=True, exist_ok=True)
