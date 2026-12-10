# yt-studio — estudio de investigación de YouTube

CLI: `python3 -m studio <cmd>` (stats, ingest, discover, refresh, top, channels, analyze, brief, show, patterns, ideas, project, local, report). Detalles: README.md.

- Datos en `data/studio.db` (SQLite). Informes en `data/reports/`. Proyectos en `projects/`.
- Análisis audiovisual = Gemini viendo el vídeo público por URL (`studio/analyze.py`). No descargar vídeos de YouTube.
- Ahorro de tokens: lee `brief`, `show --path <sección>`, `top` e informes .md; no vuelques JSON completos ni respuestas crudas de MCP en el contexto principal; delega búsquedas MCP en el subagente `trend-researcher`.
- Skills: `investigar-nicho`, `producir-video`. Subagentes en `.claude/agents/`.
- Separa siempre OBSERVADO de HIPÓTESIS.
