---
name: investigar-nicho
description: Investiga un nicho de YouTube de principio a fin con el estudio (buscar canales, mejores vídeos, analizarlos viendo y escuchando, comparar, detectar patrones, oportunidades e ideas originales). Úsalo cuando el usuario pida investigar un nicho, buscar canales/vídeos de referencia o actualizar una investigación.
---
# Investigar un nicho

Todo el estado vive en `data/studio.db`; los especialistas se comunican a través de ella y de `data/reports/`. Ahorra tokens: los análisis pesados los hace Gemini desde Python; tú lees salidas compactas (`top`, `brief`, `show --path`, informes .md).

1. **Buscar canales y vídeos** → subagente `trend-researcher` (uno para español y otro para inglés, en paralelo). Objetivo 50-100 canales.
2. **Ranking** → `python3 -m studio top --niche N --limit 60` y `--recent 60` para lo que crece ahora.
3. **Seleccionar** 15-40 vídeos: outliers altos, crecimiento reciente, variedad de canales e idiomas.
4. **Analizar** → `python3 -m studio analyze <ids>` en segundo plano (o subagente `video-analyst`). ~80K tokens de Gemini por vídeo de 10 min; ninguno de Claude.
5. **Comparar** → `python3 -m studio patterns --niche N --hypotheses` y, si se quiere más profundidad, los analistas `script-analyst`, `voice-analyst`, `editing-analyst`, `thumbnail-analyst` en paralelo.
6. **Patrones y oportunidades** → lee `data/reports/patrones_N.md` (OBSERVADO separado de HIPÓTESIS).
7-8. **Ideas** → subagente `creative-director`.
Cierra con `python3 -m studio report --niche N` (informe completo en `data/reports/informe_N.md`).

Reglas: solo vídeos públicos; no descargar de YouTube; no copiar guiones ni títulos; correlación ≠ causalidad.
