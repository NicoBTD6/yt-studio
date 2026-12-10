# yt-studio: estudio de investigación de YouTube

Sistema reutilizable para investigar nichos de vídeos largos (escenarios hipotéticos, divulgación, ciencia, historia, storytelling visual). **Ve y escucha los vídeos reales**: no se queda en los metadatos. Después compara, detecta patrones, propone ideas originales y convierte una idea en un proyecto de producción completo.

```
python3 -m studio stats                      # estado de la base de datos
python3 -m studio top --niche what-if        # ranking por rendimiento relativo
python3 -m studio analyze --top 20 --per-channel 2   # ver + escuchar con Gemini
python3 -m studio patterns --niche what-if --hypotheses
python3 -m studio ideas generate --n 10 --niche what-if
python3 -m studio project new --idea 3 && python3 -m studio project build <slug>
python3 -m studio report --niche what-if     # informe completo en data/reports/
```

En Claude Code basta con pedir: *"investiga el nicho X"* (skill `investigar-nicho`) o *"produce la idea 7"* (skill `producir-video`).

**Primera investigación (10-dic-2026, nicho what-if):** empieza por `data/reports/RESUMEN.md`. Datos: 76 canales, 539 vídeos, 65 vídeos analizados en profundidad, 4 informes de especialistas y 30 ideas originales en `data/reports/what-if_ideas.md`. Ejemplo de proyecto de producción en `projects/`.

---

## 1. Qué puede hacer realmente (comprobado)

| Capacidad | Cómo | Estado |
|---|---|---|
| Ver + escuchar un vídeo público completo (imagen, voz, música, SFX, texto en pantalla) | API de Gemini con la URL de YouTube (`file_data.file_uri`) | ✅ Probado: 9 min ≈ 56K tokens de Gemini, ~1-3 min |
| Medir cortes con precisión en el gancho | Gemini a 4 fps sobre los primeros 60 s | ✅ |
| Analizar miniaturas | Gemini con la URL de la miniatura | ✅ |
| Descubrir canales/vídeos y estadísticas | Nexlev MCP (subagente) o YouTube Data API | ✅ Nexlev · ⏳ API: falta tu clave |
| Métricas de rendimiento (outlier, vistas/día, engagement, crecimiento) | Python local sobre SQLite | ✅ |
| Cortes, loudness y pausas de archivos propios | FFmpeg (`studio local`) | ✅ |
| Transcripción local y palabras/min | faster-whisper (opcional) | Opcional |
| Investigación de temas con fuentes | Gemini + Google Search grounding | ✅ |

## 2. Limitaciones técnicas (honestas)

- **No se descargan vídeos de YouTube.** En este entorno youtube.com está bloqueado y, además, descargar va contra los términos de YouTube. El análisis lo hace Gemini con su acceso oficial a vídeos públicos por URL. Los vídeos privados, con restricción de edad o los directos no se pueden analizar.
- **Las métricas de edición de vídeos ajenos son estimaciones del modelo** (plano medio, cambios/min). En el gancho se miden a 4 fps, que es más fiable. Para medición exacta con FFmpeg necesitas el archivo (tuyo o con licencia).
- **Likes y comentarios:** Nexlev da vistas, duración y fecha, pero no siempre likes. Con la YouTube Data API se obtienen todos.
- **Crecimiento real** (vistas/día entre dos fechas) exige instantáneas: ejecuta `refresh` (con clave de API) o una nueva ingesta periódicamente. Mientras tanto se usa vistas/días desde la publicación.
- **Cuotas de Gemini:** el nivel gratuito tiene límites por minuto y por día y a veces responde 503 (saturación). El cliente reintenta y cambia de modelo solo. Todo se cachea, así que nada se paga dos veces.
- **Correlación ≠ causalidad:** los informes separan OBSERVADO (recuentos) de HIPÓTESIS (con confianza y experimento para probarlas). Con pocas muestras, las conclusiones son orientativas.

## 3. Arquitectura

```
                ┌──────────── Claude Code (orquestador, skills) ────────────┐
                │  investigar-nicho · producir-video                         │
                └───┬──────────┬───────────┬───────────┬──────────┬──────────┘
        trend-researcher   video-analyst   script/voice/editing/   creative-   production-
        (Nexlev MCP /      (analyze)       thumbnail analysts      director    director
         YouTube API)                       (show --path)          (ideas)     (project)
                │              │                 │                    │           │
                ▼              ▼                 ▼                    ▼           ▼
        ┌──────────────────── data/studio.db (SQLite) ─────────────────────────────┐
        │ channels · videos · snapshots · analyses(full/hook/thumb) · ideas · projects│
        └───────────────────────────────────────────────────────────────────────────┘
                               ▲
                 studio/gemini.py → Gemini ve y escucha el vídeo por URL
```

| Módulo | Función |
|---|---|
| `studio/db.py` | Esquema SQLite y upserts. Fuente de verdad compartida por los especialistas |
| `studio/ingest.py` | Importa JSON/TSV (formato compacto, Nexlev crudo, estilo YouTube API) |
| `studio/ytapi.py` | YouTube Data API v3 (descubrimiento y refresco sin gastar tokens) |
| `studio/metrics.py` | Outlier = vistas / mediana del canal; vistas/día; engagement; crecimiento; score |
| `studio/gemini.py` | Cliente Gemini: vídeo por URL, JSON forzado, reintentos, cadena de modelos, caché |
| `studio/prompts.py` | Prompts de análisis (guion, voz, visual, edición, gancho, miniatura), patrones e ideas |
| `studio/analyze.py` | Tres pasadas por vídeo + `brief` compacto |
| `studio/patterns.py` | Agregación OBSERVADA (outliers vs resto, ES vs EN) + HIPÓTESIS opcionales |
| `studio/ideas.py` | Banco de ideas (generación con Gemini o con el Creative Director) |
| `studio/produce.py` | Proyecto de 10 pasos: investigación → título y miniatura |
| `studio/local.py` | FFmpeg: cortes, LUFS, pausas; Whisper opcional |
| `studio/report.py` | Informes Markdown |
| `.claude/agents/` | 8 especialistas |
| `.claude/skills/` | `investigar-nicho`, `producir-video` |

### Qué contiene cada análisis
- **full** (vídeo completo a 1 fps; 0,5 fps si dura más de 15 min): resumen, formato; **guion** (gancho literal y tipo, planteamiento, estructura con tiempos y función, técnicas de retención con tiempos, giros, transiciones, curva de escalada, final, palabras/min); **voz** (humana, IA o sin voz, género, acento, tono, personalidad, velocidad, entonación, pausas, énfasis, emoción, relación con la imagen); **visual** (tipo de animación, estilo, personajes, escenarios, iluminación, paleta, cámara, transiciones, efectos, conceptos abstractos, sincronía, HUD/textos); **edición** (plano medio, cambios/min, ritmo, música, SFX, zooms, gráficos, anti-repetición); escena_log cada 20-30 s; hipótesis de por qué funciona; debilidades; replicabilidad.
- **hook** (primeros 60 s a 4 fps): cortes exactos, textos y frases literales con tiempo, eventos de sonido, primer fotograma, promesa y mecanismo del gancho, plano medio medido.
- **thumb**: texto, colores, contraste, composición, punto focal, legibilidad en móvil, tipo de título, brecha de curiosidad, coherencia título-miniatura-contenido.

## 4. Herramientas evaluadas

| Herramienta | Decisión | Motivo |
|---|---|---|
| **Gemini API** (tu clave, ya conectada) | ✅ Núcleo | Único método legítimo y probado aquí para ver y escuchar vídeos completos de YouTube |
| **Nexlev MCP** | ✅ Descubrimiento | Búsqueda semántica de canales, outliers, similares, vídeos por canal |
| **YouTube Data API v3** | ✅ Opcional, recomendado | Gratis (10K unidades/día), métricas exactas y likes; ahorra tokens de Claude |
| **vidIQ MCP** | Complemento | Útil, pero los créditos se agotan rápido |
| **FFmpeg** | ✅ Ya instalado | Cortes/loudness/pausas de archivos propios |
| **faster-whisper** | Opcional | Gemini ya transcribe; solo para archivos locales sin conexión |
| **OpenCV / PySceneDetect / librosa** | ❌ No instalados | FFmpeg cubre cortes y audio; sin vídeos descargables aportan poco |
| **yt-dlp** | ❌ No usado | Descarga contra los términos de YouTube; además está bloqueado aquí |
| **Playwright MCP** | ❌ No necesario | youtube.com está bloqueado aquí y la API/Gemini lo cubren mejor |

Dependencias de Python: solo `requests` (ya presente) y `sqlite3` (incluido). Sin coste de licencias.

## 5. Optimización de tokens de Claude
- Lo pesado (ver vídeos, generar pasos de producción) lo hace Gemini desde Python. Claude lee salidas compactas: `top`, `brief`, `show --path voz`, informes .md.
- Las respuestas grandes de MCP quedan dentro de los subagentes, que solo devuelven un resumen y escriben a la base de datos.
- Caché en `data/cache/` y en la tabla `analyses`: repetir un comando no vuelve a gastar.

## 6. Clave de YouTube (opcional, recomendado)
1. Google Cloud Console → crea un proyecto → habilita "YouTube Data API v3" → Credenciales → Clave de API.
2. En el entorno de Claude: menú del entorno → Edit → Network secrets → host `www.googleapis.com`, cabecera `x-goog-api-key`, valor = tu clave (el formulario automático no admite esa cabecera). Fuera de Claude: `export YOUTUBE_API_KEY=...`.
3. `python3 -m studio discover -q "what if" -q "qué pasaría si" --niche what-if --lang es` y `python3 -m studio refresh` (instantáneas de crecimiento).

## 7. Uso legal y ético
Solo vídeos públicos. Sin descargas, sin acceso a contenido privado o protegido. El análisis sirve para entender técnicas: las ideas y los guiones deben ser originales (el Creative Director descarta ideas demasiado parecidas a vídeos existentes).

## 8. Notas de uso
- Si un ID de vídeo empieza por `-`, sepáralo con `--`: `python3 -m studio analyze --kinds full,hook -- -GFNcSZYgtY`.
- Varios procesos en paralelo: `--shard 1/3`, `--shard 2/3`, `--shard 3/3`.
- Grupo de control (vídeos normales de los mismos canales, para no confundir correlación con causalidad): `analyze --controls 12`.
- `python3 -m studio stats` muestra qué modelos de Gemini han agotado la cuota de hoy.

## 9. Tests
`python3 -m pytest -q tests`
