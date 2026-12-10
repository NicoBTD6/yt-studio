# What-if — Editing Analyst (+ vista Video Analyst: estilo visual)

Muestra: 65 vídeos largos analizados (53 outliers x≥2, 12 control x≈1; 25 ES, 40 EN). Fecha: 2026-12-10.
Script de extracción: `/tmp/claude-0/s/297221839339/scratchpad/ed.py` + `st.py` (no se usó `show` vídeo a vídeo).

**Fiabilidad de los datos**
- Pase full: 49/65 hechos con modelos *Lite*; sus métricas de edición (plano medio, cambios/min) son estimaciones gruesas y casi constantes (plano 3–5 s, 12–20 cambios/min en ~90 % de vídeos, con valores absurdos tipo 541 s o 600 s en tomas continuas). No se usan para conclusiones de ritmo.
- Pase hook (4 fps, primeros 60 s): 51/65 Lite, 14 Full. Es la métrica de ritmo más fiable. 1 caso sospechoso (Minute Zero «Time Ran Backwards», 59 cortes exactamente cada 1,0 s: casi seguro artefacto).
- **Confusión de modelo**: los 12 controles se analizaron con Lite; los análisis Full se concentran en los top outliers. Los Full cuentan menos cortes (mediana 11,5/min vs 17 Lite). Por eso las comparaciones se repiten solo dentro de Lite.
- Los recuentos de transiciones/efectos/HUD salen de búsqueda de palabras clave en texto libre generado por el modelo: indicativos, no medidos.

---

## OBSERVADO

### 1. Ritmo del gancho (pase hook, primeros 60 s)

| Grupo | n | cortes/min gancho (mediana) | plano medio gancho (s) | vídeos ≤6 cortes/min | vídeos ≥20 cortes/min | textos en pantalla en gancho (mediana) |
|---|---|---|---|---|---|---|
| Todos | 65 | 17 | 3,33 | 9 | 21 | 11 |
| Outliers x≥2 | 53 | 15 | 3,75 | 8 | 16 | 12 |
| Control x<2 | 12 | 19 | 3,0 | 1 | 5 | 9 |
| x≥10 | 22 | **10,5** | **5,2** | 7 | 4 | **16** |
| 2≤x<10 | 31 | 18 | 3,2 | 1 | 12 | 9 |
| Solo Lite, x≥10 | 10 | 9,5 | 5,7 | 3 | 2 | — |
| Solo Lite, outliers | 39 | 17 | 3,3 | 4 | 13 | — |
| Solo Lite, control | 12 | 19 | 3,0 | 1 | 5 | — |
| ES | 25 | 16 | 3,5 | 1 | 6 | 10 |
| EN | 40 | 17 | 3,3 | 8 | 15 | 12,5 |
| ES outliers | 21 | 17 | 3,3 | 1 | 6 | 10 |
| EN outliers | 32 | 14 | 4,0 | 7 | 10 | 13 |

- Correlación de Spearman cortes/min vs x: **−0,37** (n=65); dentro de outliers −0,41 (n=53). Textos en gancho vs x: +0,34.
- La diferencia se mantiene dentro de Lite (x≥10: 9,5 vs control: 19), así que no es solo efecto del modelo.
- **Pero es sobre todo entre canales, no dentro del canal**: Miko 43 cortes/min (x29) y 44 (x1,0); Ifverse 24 (x34) y 24 (x1,0); Minute Zero 1–3 cortes/min tanto en x56 como en x1,15. El ritmo es una firma del canal/formato.
- Ganchos de plano largo (≤6 cortes/min) son casi exclusivos de EN y de top outliers: Minute Zero «Sped Up» (1 corte en 60 s, a 5,8 s; x56), What If Sim «Earth Spun Faster» (2 cortes, x45), Minute Zero «Time Sped Up» (3, x47), What If Animations «shrank» (3, x81), OutwardAnimates «Sundial» (0 cortes, x22), Δ Delta «Population» (5, x21). En todos ellos el «cambio visual» lo pone la cámara continua (POV/zoom infinito/time-lapse) + HUD con números que suben, no el corte.
- Extremo opuesto (ganchos de 40–53 cortes/min): Miko (Goku x6,4; Weights x29; Saitama x1,0), Versión Extrema (51, x7), ¿Y Si? en Español (32, x7). Funciona y falla en el mismo canal.

### 2. Sonido en el gancho (tipos de evento, % de vídeos con al menos uno)

| Evento | Todos | Outliers | Control | ES | EN | Hook Full (n=14) |
|---|---|---|---|---|---|---|
| musica_entra | 97 | 96 | 100 | 100 | 95 | 93 |
| sfx | 85 | 83 | 92 | 80 | 88 | 93 |
| impacto | 52 | 53 | 50 | **36** | **62** | 64 |
| whoosh | 35 | 36 | 33 | **24** | **42** | 57 |
| musica_cambia | 20 | 21 | 17 | 16 | 22 | 36 |
| silencio | 8 | 8 (x≥10: 18) | 8 | 8 | 8 | 21 |

- Mediana 4 eventos sonoros en el gancho en todos los grupos (Full detecta más: 7,5 → Lite infradetecta sonido).
- Silencio deliberado al inicio aparece en 4/22 de x≥10 (What If Effect x210, OutwardAnimates x22, Escenario Oscuro x26 …) frente a 1/12 control. n muy pequeño.
- Música: EN dominada por synth/ambient electrónico (30/40 menciones); ES más piano/lo-fi/acústica y orquestal emotiva.

### 3. Transiciones, efectos, cámara, HUD (palabras clave en campos visual + edicion; % de vídeos)

| Rasgo | Todos | x≥10 (22) | 2–10 (31) | Control (12) | ES (25) | EN (40) |
|---|---|---|---|---|---|---|
| HUD / contador / reloj / medidor (cualquiera) | 88 | 95 | 84 | 83 | 84 | 90 |
| Contador numérico explícito | 57 | 59 | 52 | 67 | 52 | 60 |
| HUD en esquinas superiores (persistente) | 32 | 50 | 19 | 33 | **8** | **48** |
| Barra de progreso / medidor | 31 | 18 | 29 | 58 | 36 | 28 |
| Fundido (a negro/blanco/encadenado) | 72 | 59 | 84 | 67 | 80 | 68 |
| Corte seco/directo | 49 | 45 | 45 | 67 | 44 | 52 |
| Zoom | 82 | 77 | 87 | 75 | 92 | 75 |
| Paneo / travelling | 46 | 50 | 39 | 58 | 36 | 52 |
| Cámara fija / frontal | 32 | 59 | 26 | 0 | 32 | 32 |
| POV primera persona | 9 | 18 | 3 | 8 | **0** | 15 |
| Partículas | 58 | 50 | 65 | 58 | 68 | 52 |
| Glow / neón | 26 | 23 | 32 | 17 | **44** | 15 |
| Motion blur / líneas de velocidad | 11 | 18 | 3 | 17 | 0 | 18 |
| Flash / destello | 25 | 23 | 29 | 17 | 32 | 20 |
| Barrido/whip, match cut, split screen | ≤5 | — | — | — | — | — |

Transiciones más citadas (texto libre): «cortes directos», «fundido a negro», «desplazamiento lateral», «zoom continuo hacia/desde» (cambio de escala), «cambio de era/día con rótulo grande». Efectos más citados: partículas (polvo/nieve/chispas), ondas de choque, brillos, líneas de velocidad, HUD tipo videojuego. Anti‑repetición casi universal: **cambiar de escenario/escala en cada beat** (calle → océano → órbita → galaxia) y **introducir un nuevo hito del contador**.

### 4. Estilo visual y animación (vista Video Analyst)

| Tipo de animación | x≥10 (22) | 2–10 (31) | Control (12) | ES (25) | EN (40) |
|---|---|---|---|---|---|
| 3d_low_poly | **11 (50 %)** | 6 (19 %) | 3 (25 %) | 3 | 17 |
| 2d_vectorial | 4 (18 %) | 17 (55 %) | 6 (50 %) | 11 | 16 |
| 2d_ilustrada | 3 | 4 | 1 | 5 | 3 |
| 3d_toon | 1 | 3 | 2 | 3 | 3 |
| motion_graphics | 2 | 0 | 0 | 2 | 0 |
| otros (3d_realista, imágenes IA) | 1 | 1 | 0 | 1 | 1 |

- **Stickman** (monigote de cabeza esférica negra, colores planos) es el estilo por defecto del nicho: 28/65 vídeos; 18/31 en outliers moderados (2–10x), 6/12 controles, pero solo 4/22 en x≥10. ES 13/25.
- Estética **«simulador/videojuego»** (3D low-poly limpio, HUD científico en esquinas, POV o cámara continua): 9/22 en x≥10 vs 7/43 en el resto. Ejemplos: Minute Zero, What If Sim, What If Calculated, What would happen?, Δ Delta, Simulation exe.
- Paleta: fondos oscuros con acentos neón/amarillo-blanco para texto (ES 13/25 «oscuro/neón»); EN 3D usa atardecer cálido → negro espacial (progresión de color = progresión de escala).
- Tipografía: sans-serif bold blanca/amarilla en cajas oscuras (casi universal); los canales 3D top combinan sans-serif para el HUD de datos + serif elegante abajo para la narración (Minute Zero, What If Sim, What If Animations).
- ES: casi todo 2D (stickman, cómic, anime); 0 vídeos POV, 0 motion blur, HUD persistente en esquinas solo en 2/25. Los ES top son 2D con UI/infografía (Primer Nivel x54: medidores neón sobre la cabeza; Simetría Rota x41: HUD de laboratorio + zoom continuo; Escenario Oscuro x26: UI noir/terminal).

### 5. Duración
- Mediana 10,1 min; ES 13,2 vs EN 9,0. Spearman duración vs x: −0,22 (débil).

---

## HIPÓTESIS

1. **En el gancho, «movimiento continuo + números que cambian» rinde al menos igual que cortar rápido; el top del nicho corta menos.** x≥10: 10,5 cortes/min y 5,2 s/plano vs 18–19 en el resto (también dentro de Lite). Pero es diferencia entre canales, no dentro del canal. · Confianza: **media** (la dirección se repite, la causa no). · Prueba: mismo guion de 60 s en dos montajes, (A) toma continua POV/zoom con HUD de contador que sube cada 3–5 s y (B) cortes cada ~3 s; comparar la retención a los 30 s y a 1 min en 3 pares de vídeos.
2. **El contador/HUD persistente es requisito de entrada (88 %), no ventaja; lo que separa el top es que el HUD *sustituya* al corte como fuente de novedad.** · Confianza: media. · Prueba: contar en tus vídeos cuántos «cambios de dato en el HUD» hay por minuto y cruzarlo con la curva de retención; el objetivo es un cambio visible (dato, corte o hito) cada ≤4 s.
3. **El 3D low-poly «simulador» está sobrerrepresentado en el top (50 % de x≥10 vs 19 % en 2–10x) y está casi vacío en español (3/25).** Oportunidad ES. · Confianza: media-baja (pocos canales EN lo dominan: Minute Zero, Δ Delta, What If Sim; un mismo canal produce el control de Minute Zero x1,15 con ese estilo). · Prueba: 2–3 vídeos ES en 3D low-poly POV con HUD en esquinas frente a tu formato 2D, mismo tipo de premisa «…y no pudiera parar».
4. **El stickman 2D es el «estilo seguro»: da outliers moderados (2–10x) pero rara vez picos x≥10 (4/22).** · Confianza: baja-media. · Prueba: no hay forma barata de aislarlo; vigilar si los próximos x≥10 ES salen de 2D con UI/infografía fuerte (Primer Nivel, Simetría Rota) o de stickman puro.
5. **Más texto en pantalla en el gancho acompaña al rendimiento** (16 textos en x≥10 vs 9 en el resto; ρ=+0,34): frases cortas en pantalla sincronizadas con la voz (ver Minute Zero: 16 frases en 60 s). · Confianza: media-baja (los ganchos de plano largo necesitan el texto como «corte»). · Prueba: A/B de los primeros 60 s con y sin subtítulo-frase grande en cada beat.
6. **El diseño sonoro EN es más «percusivo»** (impacto 62 % vs 36 % ES; whoosh 42 % vs 24 %); los ES pueden tener margen marcando cada salto de escala con impacto/whoosh. · Confianza: baja (Lite infradetecta sonido y no hay diferencia outlier vs control: 53 vs 50 %). · Prueba: revisión manual de 5 ganchos ES y 5 EN top con forma de onda.
7. **Un silencio de 0,5–2 s al arranque (antes de que entre la música) es una marca de algunos top** (4/22 en x≥10 vs 1/12 control). · Confianza: baja (n=5). · Prueba: A/B en miniatura del primer segundo en 2 vídeos.

### Qué falta / qué analizar
- Re-analizar con modelo Full (no Lite) el pase hook de los 12 controles y de ~10 outliers 2–10x para eliminar la confusión de modelo en cortes/min y sonido.
- Re-hacer el pase hook de Minute Zero «What If Time Ran Backwards» (cortes regulares cada 1 s, probable artefacto).
- Más controles por canal (hoy 12) sobre todo de canales 3D EN (Minute Zero, Δ Delta, What If Sim) y ES 2D top (Primer Nivel, Simetría Rota, Escenario Oscuro) para separar estilo del canal frente a ejecución.
- Las métricas de edición del pase full (plano medio, cambios/min) no son utilizables: valores casi constantes; considerar medirlas con detección de escenas real (ffmpeg scene) en lugar del modelo.
