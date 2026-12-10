---
name: producir-video
description: Convierte una idea (de la base de ideas o nueva) en un proyecto de vídeo completo de 10 pasos (investigación, concepto, guion, escenas, storyboard, visuales, voz, música/SFX, edición, título y miniatura). Úsalo cuando el usuario quiera producir o planificar un vídeo.
---
# Producir un vídeo

1. Elige la idea: `python3 -m studio ideas list` / `ideas show --id N` (o crea una con `project new --title "..."`).
2. `python3 -m studio project new --idea N --channel '{"canal":"...","voz":"...","estilo":"...","duracion_min":12}'`
3. `python3 -m studio project build <slug>` (Gemini redacta los 10 pasos; el 01 con búsqueda web y fuentes).
4. Revisión con el subagente `production-director` o directamente: refuerza gancho, ritmo y verificación de datos; regenera pasos con `--step 0X --force`.
5. Entrega: carpeta `projects/<slug>/`.
