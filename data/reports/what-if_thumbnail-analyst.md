# What-if — Thumbnail Analyst (miniaturas + títulos)

Fecha: 2026-12-10. Fuentes: 65 análisis `kind='thumb'` (+`hook`) y 539 vídeos largos de `metrics.ranked(niche="what-if")` (67 canales; 289 de canales EN, 250 de canales ES).
x = vistas / mediana del canal. Scripts: `/tmp/claude-0/s/297221839339/scratchpad/{thumb,agg,titles}.py`.

**Avisos de muestra**
- Miniaturas: 53 outliers (x≥2) contra solo 12 de control, y 6 de esos 12 tienen x=1.0 exacto. El grupo de control es pequeño: cualquier diferencia de menos de 25 puntos porcentuales (pp) puede ser ruido.
- Títulos: 82 de los 250 títulos de canales ES (33 %) vienen autotraducidos al inglés (CuriosaMente 13, Homo Curioso 12, Palito-Logía 12, Neurika 11, Primer Nivel 8…). En los 65 analizados son 6 de 25. Para el análisis por idioma hay un subconjunto aparte: «ES con título en español» (n=168, detección heurística).
- 55 de los 539 vídeos tienen x=1.0 exacto (mediana del canal). La edad no sesga: la mediana es 31 días en el cuartil superior y 25 en el inferior.

## OBSERVADO

### A. Miniaturas (n=65; OUT=53, CTL=12)
| Rasgo | OUT | CTL | Lectura |
|---|---|---|---|
| Contraste alto | 53/53 | 12/12 | Requisito de entrada; no distingue grupos |
| Legible en móvil | 53/53 | 12/12 | ídem |
| Ilustración dedicada / captura del vídeo | 45 / 8 | 10 / 2 | Igual proporción (85 % / 15 %) |
| Personaje o cara presente | 45/53 (85 %) | 11/12 (92 %) | Sin diferencia |
| Texto con número, % o ∞ | 32/53 (60 %) | 4/12 (33 %) | **+27 pp en OUT** |
| Palabras de texto (media / mediana) | 4.4 / 3 | 3.2 / 2 | OUT algo más largo; el bloque 1-3 palabras domina en ambos |
| Sin texto | 3/53 | 1/12 | — |
| Título con número | 24/53 (45 %) | 3/12 (25 %) | +20 pp |
| Tipo de título `pregunta_what_if` | 44/53 (83 %) | 9/12 (75 %) | Formato base |
| Colores más frecuentes | azul 28, blanco 28, negro 27, amarillo 25, rojo 19 | amarillo 10, azul 8, blanco 6, negro 6 | Paleta azul/negro + amarillo/rojo en ambos |
| Relación título-miniatura «se complementan» | ~49/53 | ~10/12 | Casi nunca repiten el título literal |
| Promesa cumplida | ~51/53 | ~11/12 | Sin clickbait engañoso en la muestra |

Por idioma (canal), todos los ES usan ilustración dedicada (25/25) y casi todos llevan cara (24/25). Las 10 «capturas del vídeo» son todas EN, y 7 de ellas pertenecen al formato HUD de Minute Zero y similares.

Arquetipos de texto que aparecen en los outliers:
1. **Contador / HUD de estado** («YOUR SPEED 1,235 km/h AND STILL SPEEDING UP», x56; «YOUR SIZE 95 µm AND STILL SHRINKING», x81; «ONE DAY LASTS 1 h 24 m», x45; «ONE SECOND FOR YOU 1 year», x47). Mismo formato con x bajo: «ONE JUMP 5.7m…» (gravedad), x1.15.
2. **Etiqueta de valor extremo** («AGE: 0 IQ: ∞», x211; «1000 LB», x29; «500 IQ», x10; «0.0001s», x7; «100 TRILLION POPULATION», x21).
3. **Contraste de dos cifras** antes/después o tú/otros: «3% 97%» (x54), «100% 71%» (x6.9), «25 AÑOS 5 AÑOS» (x7), «NAVY SEAL 6 AÑOS» (x3.2), «3s 3 YEARS» (x8).
4. **Frase-reacción corta con punto final** («TOO SLOW.», x34 y x3.9; «PAUSED.», x3.2; «NOT DROWNING.», x2.95; «YA EMPEZÓ.», x26). Aparece también en el control: «UP IS DOWN.» x1.0, «DON'T RUN...» x1.0.

En los 12 de control predominan frases sin cifra («NADIE TE VE», «TOO BIG?», «sorry..», «DOS CORAZONES»).

### B. Títulos, análisis amplio (n=539; cuartil superior x≥1.62, n=137, contra cuartil inferior x≤0.69, n=136)
| Rasgo | Q4 (top) | Q1 (bot) | Cola x≥5 (n=40) | x<1 (n=241) |
|---|---|---|---|---|
| Palabras (media) | 9.3 | 9.5 | — | — |
| Caracteres (media) | 49.9 | 49.7 | — | — |
| Empieza por «What if» / «¿Qué pasaría si» / «¿Y si» | 70 % | 69 % | 72 % | 66 % |
| «What if you…» (2.ª persona) | 49 % | 52 % | 48 % | 48 % |
| «…couldn't stop» / kept / forever / every second | 13 % | 18 % | **28 %** | 12 % |
| Contiene número | 41 % | 35 % | 38 % | 32 % |
| Multiplicador o extremo (10x, %, infinite, googol, trillion) | 17 % | 12 % | 22 % | 12 % |
| Palabra en MAYÚSCULAS (≥3 letras) | 15 % | 19 % | 10 % | 20 % |
| Signo «?» | 80 % | 75 % | 82 % | 73 % |
| Emoji | 0 % | 0 % | 0 % | 0 % |
| «IQ» | 5 % | 4 % | 8 % | 2 % |

- **«…and couldn't stop» es una apuesta de alta varianza.** Hay 60 vídeos con el patrón, con mediana x≈0.7, pero 11 de ellos llegan a x≥5 (6 de los 20 mayores outliers del nicho). En Minute Zero, el mismo formato va de x0.16 a x56.
- **Comparación dentro del mismo canal** (canales con ≥8 vídeos, mediana con rasgo frente a sin rasgo):
  - Número en el título: ×1.32 (mejor en 11 de 18 canales).
  - Lapso temporal (años, días, segundos): ×1.65 (7 de 10 canales).
  - Multiplicador extremo: ×0.68 (2 de 9 canales).
  - «What if you»: ×1.15 (7 de 11 canales).
  - MAYÚSCULAS: ×1.10 (9 de 12 canales).
- **Por idioma:**
  - Canales EN (n=289): 83 % empieza por «What if». Hay poca diferencia entre cuartiles; las MAYÚSCULAS aparecen menos en el superior (5 % frente a 10 %).
  - ES con título en español (n=168): el número aparece en el 40 % del cuartil superior frente al 17 % del inferior; el lapso temporal, 21 % frente a 10 %. Los títulos del cuartil superior son más cortos (9.7 frente a 11.1 palabras) y llevan menos MAYÚSCULAS (30 % frente a 40 %). «Couldn't stop» casi no existe en español (4 %).
- **Palabras más presentes en el cuartil superior:** time, 500, 10, faster, second, up, see, everyone. **En el inferior:** life, real, earth, fueras, volvieras/kínder (es decir, «volver al kínder con la mente de…» ya está saturado).
- Los outliers extremos se concentran en canales EN y en ES autotraducidos (Primer Nivel x54, «What If You Could See How Much Everyone Loves You?»).

## HIPÓTESIS
1. **Una cifra concreta en la miniatura o en el título sube el CTR** (por ejemplo «1,235 km/h», «3% 97%», «7 DÍAS»). Confianza **media**: aparece en las miniaturas (+27 pp, aunque el control es pequeño), en títulos ES (+23 pp) y dentro de los canales (×1.32). Cómo probarla: test A/B de miniatura con la misma ilustración, con y sin cifra.
2. **El HUD de «estado + AND STILL …» combinado con «and couldn't stop» es el formato con más techo, pero también con más riesgo de fallar.** Confianza **media**: 28 % de la cola x≥5 frente a 12 % de x<1, pero mediana de 0.7. Cómo probarla: una serie de 3-4 vídeos con premisas de magnitud física continua (tamaño, velocidad, tiempo), midiendo vistas por día a 7 días. Es poco probado en español, así que puede ser una ventaja de ser el primero.
3. **El contraste de dos cifras (tú frente a otros, antes frente a después) funciona en premisas sociales o emocionales.** Confianza **baja-media** (n≈5, todos outliers). Cómo probarla: aplicarlo a una premisa de relaciones o percepción.
4. **Las MAYÚSCULAS en el título y los títulos largos no ayudan en español.** Confianza **baja**. Cómo probarla: alternar el estilo del título en el mismo canal.
5. **Contraste alto, cara expresiva e ilustración dedicada son requisitos mínimos, no diferenciales.** Confianza **alta** en que el nicho entero los usa (65/65 con contraste alto, 86 % con cara) y **baja** en cuanto a su efecto causal.
6. **Las premisas de «volver al kínder», «reencarnar con recuerdos» y «IQ infinito» están saturadas.** Confianza **baja-media**: el IQ aún gana en la cola (8 % frente a 2 %), pero kínder y volvieras aparecen sobre todo en el cuartil inferior. Cómo probarla: buscar un ángulo nuevo dentro de la misma premisa.

## Huecos
- Hay solo 12 vídeos de control con análisis de miniatura. Conviene analizar unos 15-20 vídeos más con x<0.7 de canales que ya tienen outliers (Minute Zero, Ifverse, What If Sim, Δ Delta, Giro Imposible, HUMANO 2.0) para comparar dentro de cada canal.
- La detección de idioma y de rasgos en los títulos es heurística (regex).
