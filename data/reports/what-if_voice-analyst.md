# Voice Analyst — nicho: what-if

Muestra: 65 vídeos con análisis `full` + `hook` (53 outliers x≥2, 12 de control x<2; 25 ES, 40 EN; 29 canales).
Extracción: `/tmp/claude-0/s/297221839339/scratchpad/voz.py` (sección `voz`, `guion.palabras_por_minuto_estimadas`, `edicion.musica/efectos_sonido`, y del análisis `hook`: frases con tiempo y eventos de sonido de los primeros ~60 s).
Categorías de tono/personalidad: agrupadas por palabras clave (regex) sobre el texto libre; un vídeo puede caer en varias.

## Advertencias de calidad de datos (leer antes que nada)

1. **49/65 análisis (75 %) son de modelos Lite** (`*-flash-lite*`). **Los 12 controles son todos Lite**; de los 16 no-Lite, todos son outliers. Cualquier diferencia outlier vs control está confundida con el modelo que escribió la descripción.
2. **Las palabras/min de los Lite no son mediciones**: 28/49 Lite ponen exactamente 150 ppm; 0/16 no-Lite lo hacen (rango no-Lite con voz: 45–145, mediana 132). La "diferencia" 140 (outliers) vs 150 (control) del informe de patrones es un artefacto de esto.
3. **El tipo de voz (humana / IA) es poco fiable**: dentro del mismo canal (misma voz) cambia entre análisis en 8 de 16 canales con varios vídeos (p. ej. Giro Imposible humana/ia_tts/humana; Homo Curioso humana/ia_tts/humana; Alternate You humana/ia_tts/ia_tts).
4. **Alucinación confirmada en Minute Zero**: los 2 análisis no-Lite dicen `sin_voz` (texto en pantalla) — correcto —, pero los 3 Lite inventan narrador (`humana` ×2, `ia_tts` ×1, con 45–110 ppm). Sospecha similar en What If Animations y OutwardAnimates (`texto_en_pantalla_como_narracion=true` con 35–45 ppm).
5. El outlier x se calcula contra la mediana del propio canal, y la voz es casi constante dentro de un canal. **La voz apenas puede explicar por qué un vídeo concreto es outlier**; describe la norma del nicho, no la causa del éxito.
6. Las ppm del gancho (abajo) se calculan con `frases_dichas` y sus tiempos: en vídeos EN las frases están traducidas al español, así que solo son orientativas en ES.

## OBSERVADO

### Tipo, género, velocidad
| | Todos (65) | Outliers (53) | Control (12) | ES (25) | EN (40) |
|---|---|---|---|---|---|
| humana / ia_tts / sin voz / mixta | 41/20/3/1 | 32/17/3/1 | 9/3/0/0 | 17/8/0/0 | 24/12/3/1 |
| Masculina | 61 (94 %) | 49 | 12 | 25 (100 %) | 36 |
| Velocidad "media" | 56 | 45 | 11 | 24 | 32 (5 "lenta") |
| ppm (guion, estimado) | med 142,5 | med 140 | med 150 | med 140 (125–155) | med 145 |
| ppm gancho (medido aprox.) | med 141 | med 143 | med 136 | med 145 (ES outliers 146) | med 131 |
| Texto en pantalla como narración | 7 (11 %) | 7 | 0 | 0 | 7 |
| Música de fondo | 65/65 | 53/53 | 12/12 | 25/25 | 40/40 |

- Sin voz solo funciona en EN y en un formato muy concreto: Minute Zero (x56, x47) y What If Sim (x45), POV con texto en pantalla + ambient synth.
- La única voz femenina: One Small If (x2,95, Lite). ES: 25/25 masculina.
- Acento ES: 21/25 "neutro/latino"; 4 peninsular (todos HUMANO 2.0, x1,0–9,1).

### Tono (vídeos con voz)
| Categoría | Outliers (50) | Control (12) | ES (25) | EN (37) |
|---|---|---|---|---|
| calmado/sereno | 19 (38 %) | 5 | 5 | 19 (51 %) |
| cálido/cercano | 16 (32 %) | 3 | **12 (48 %)** | 7 (19 %) |
| serio/sobrio/documental | 15 (30 %) | 2 | 4 | 13 |
| dramático/épico/ominoso | 13 (26 %) | 0 | 5 | 8 |
| reflexivo/contemplativo | 12 (24 %) | 3 | 6 | 9 |
| didáctico/divulgativo | 11 (22 %) | 3 | 5 | 9 |
| irónico/humor | 9 (18 %) | **5 (42 %)** | 5 | 9 |
| dinámico/enérgico | 7 (14 %) | 4 (33 %) | 5 | 6 |

### Personalidad
| Categoría | Outliers (50) | Control (12) | ES (25) | EN (37) |
|---|---|---|---|---|
| omnisciente/observador | 25 | 8 | 10 | 23 (62 %) |
| divulgador/científico | 23 | 4 | 10 | 17 |
| amigo/cómplice/cercano | 15 | 3 | **13 (52 %)** | 5 (14 %) |
| irónico/cómico | 2 | 2 | 1 | 3 |

- Dentro de ES: controles (4, todos Lite) → 3/4 irónico/humor; outliers ES (21) → 2/21 irónico, 10/21 cálido/cercano, 5/21 dramático.
- Pares en el mismo canal: YsiVerso x8,1 "cálido, cómplice" vs x1,0 "irónico, conversacional, humor negro"; Giro Imposible x6,3 "cálido, empático, suspense" vs x1,0 "ligeramente cómico, divertida"; Homo Curioso x5,6 "intrigante, calma" vs x0,93 "entusiasta, irónico". Mismo narrador: la diferencia la describe el contenido/guion, no la voz.

### Pausas, énfasis, relación con imagen
- Énfasis en **cifras/números/escalas**: 31/53 outliers, 8/12 control, 26/40 EN, 13/25 ES. Ej.: Miko x29 "énfasis en '4,000 pounds'"; Primer Nivel x54 "marca las cifras de porcentajes"; Escenario Oscuro x26 "verbos de acción y porcentajes".
- Pausas descritas como "dramáticas / antes de la revelación": 15/53 outliers vs 2/12 control (descripciones Lite son genéricas: "estratégicas", "para_énfasis").
- Relación con imagen: prácticamente 65/65 "sincronía perfecta / describe lo que se ve". No discrimina.
- Gancho: mediana 5 huecos ≥4 s entre frases en los primeros ~60 s (igual en todos los grupos) → la voz no es continua; se deja respirar la imagen/SFX. Eventos de sonido en el gancho: mediana 4 (sfx 138, entrada de música 51, impacto 42, whoosh 32 en outliers).

### Música y SFX
| | Outliers (53) | Control (12) | ES (25) | EN (40) |
|---|---|---|---|---|
| ambient/synth/dron | 35 | 8 | 11 | 32 |
| suspense/misterio/tensión | 36 | 8 | 19 | 25 |
| orquestal/cinematográfica | 16 | 1 | 6 | 11 |
| piano | 11 | 1 | 7 | 5 |
| melancólica/emotiva | 13 | 1 | 6 | 8 |
| lúdica/alegre/arcade/lofi | 12 | 4 | 7 | 9 |

- Patrón recurrente en outliers no-Lite: música que **evoluciona con la escalada** (Miko "minimalista en lo trágico"; Δ Delta "aumenta en capas según crece el desastre"; What If Sim "más caótica según aumenta la velocidad").
- SFX: siempre presentes; en outliers ES predominan foley concreto (cadenas, pasos, latidos, pitidos de monitor, tic-tac).

### Mejores ejemplos ES (análisis no-Lite, más fiables)
- Primer Nivel x53,9 — humana, latino, "emotivo, reflexivo, juvenil", 1.ª persona, pausas dramáticas en cifras, piano+guitarra. ppm gancho 178.
- Simetría Rota x41,2 — humana, neutro cuidado, "cálido, pedagógico, asombrado", 132 ppm, ambient downtempo.
- Escenario Oscuro x26,0 — **IA TTS**, neutro suave, "grave, sobrio, inquietante", 125 ppm, dron + pulsos synth (25,6 min).
- Don Zombi x9,2 — **IA TTS**, "serio, documental", 125 ppm, foley detallado.
- HUMANO 2.0 x9,1 — humana, peninsular, "cálido, introspectivo, cinematográfico", 138 ppm.
- YsiVerso x8,1 — humana, "cálido, cómplice, ligeramente irónico", 135 ppm.

## HIPÓTESIS

1. **Una voz IA bien dirigida no penaliza en ES.** 8/21 outliers ES llevan IA (según etiqueta), incluidos Escenario Oscuro x26 y Don Zombi x9 (no-Lite). Confianza: media (etiqueta humana/IA ruidosa). Prueba: 2 vídeos con mismo guion/visual alternando TTS vs voz grabada en el mismo canal; comparar retención a 30 s y % visto.
2. **En ES gana el narrador cálido-cómplice con tono serio de fondo, no el cómico.** ES outliers: 48 % cálido/cercano, 10 % irónico; controles ES 3/4 irónicos. Confianza: baja (n control ES = 4, todos Lite, y es el guion el que es cómico). Prueba: mismo tema, dos guiones (humor ligero vs empatía+tensión) en vídeos consecutivos; métrica: % visto y x a 14 días.
3. **Ritmo ~130–145 ppm con pausas de 0,6–1,2 s antes de cada cifra/revelación.** No-Lite con voz: mediana 132; ES outliers gancho ~146. Confianza: media en el rango, baja en el efecto. Prueba: A/B de velocidad (1,0x vs 1,1x) en el gancho, mirando retención a 30 s.
4. **La música que escala con la historia aporta más que el tipo de voz.** Descrita así en la mayoría de outliers no-Lite; nunca falta música. Confianza: baja (no hay control sin música). Prueba: versión con música plana vs música con 3 subidas marcadas.
5. **Sin voz (solo texto) es viable solo en formato POV-contador en EN**; no hay ningún caso ES. Confianza: media para "no hay evidencia en ES". Prueba: un vídeo ES sin voz estilo POV como experimento aislado.
6. **Voz masculina = norma, no ventaja demostrada.** 94 %; solo 1 femenina. Confianza: baja de que sea causal (no hay contraste). Una voz femenina sería diferenciación, sin datos que la respalden.

## Recomendación: dirección de voz para un canal en español (perfil TTS)

Perfil "narrador cálido-tenso" (basado en Primer Nivel, Simetría Rota, Escenario Oscuro, HUMANO 2.0):

- Voz: masculina adulta (30–45 años), grave-media, timbre cálido, sin "voz de locutor de anuncio".
- Acento: español neutro (latino suave) si el público es global; peninsular neutro si el público objetivo es España (HUMANO 2.0 muestra que funciona: x9,1). Elegir uno y no cambiarlo.
- Persona: narrador omnisciente que habla de "tú" como cómplice; empático, nunca burlón. El humor, si lo hay, va en el guion, dicho en seco.
- Velocidad: 135–145 ppm de media; gancho (0–15 s) a ~150 ppm; frases de revelación más lentas (~110 ppm).
- Pausas: 0,6–1,0 s antes de cada cifra o giro; 1,5–2 s tras un remate grande, dejando sonar SFX/música. Nunca silencio sin música.
- Énfasis: cifras, plazos, escalas ("tres mil", "día siete") y verbos de acción; bajar el tono al final de frases concluyentes.
- Emoción: curiosidad → tensión contenida → asombro/melancolía en el clímax. Sin gritos ni pánico histriónico.
- Mezcla: voz a −14 LUFS integrado aprox., música 15–20 dB por debajo; música ambient/synth o piano que sube por capas con la escalada; foley concreto (latidos, tic-tac, pitidos, pasos).

Plantilla de prompt para TTS con dirección por texto (formato tipo Gemini TTS):

```
# AUDIO PROFILE
Narrador masculino adulto, voz grave-media y cálida, español neutro, tono de documental íntimo.
## DIRECTOR'S NOTES
Habla al oyente de tú, como un cómplice que le cuenta algo increíble. Ritmo ágil (≈140 palabras por minuto),
más rápido en la primera frase. Pausa breve antes de cada cifra y enfatízala. Tensión contenida, sin gritar;
asombro sereno en las revelaciones. Baja la entonación al final de las frases rotundas.
## TRANSCRIPT
<guion>
```
Para ElevenLabs (o similar): estabilidad 40–50 %, similitud 75 %, estilo 15–25 %, velocidad 1,0–1,1x; marcar las pausas en el guion con puntos y comas ("Tres mil. Tres mil personas.").

## Qué falta / siguientes pasos
- Reanalizar con un modelo no-Lite (3.5/3.8-flash) al menos los 12 controles y los outliers ES Lite, para que la comparación outlier vs control no dependa del modelo: prioridad Homo Curioso (x0,93 y x5,6), Giro Imposible (x1,0 y x6,3), YsiVerso (x1,0 y x4,41), HUMANO 2.0 (x1,0 y x4,42), ¿Y Si? en Español (x3,48 y x6,99).
- Reanalizar los 3 Minute Zero Lite (narrador inventado) y What If Animations / OutwardAnimates.
- Medir de verdad las ppm con la transcripción de audio (p. ej. faster-whisper) en lugar de la estimación del modelo.
- Faltan controles ES (solo 4): añadir 6–8 vídeos x≈1 de canales ES para contrastar.
