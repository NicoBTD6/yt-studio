# Script Analyst: nicho what-if

Muestra: 65 vídeos con análisis `full` (53 outliers con x≥2 y 12 de control con x<2; 25 ES, de ellos 21 outliers y 4 control; 40 EN, de ellos 32 outliers y 8 control). x = vistas / mediana del canal.
Método: extracción de `guion` con `/tmp/claude-0/s/297221839339/scratchpad/guion.py` + `agg.py` / `fix.py` / `more.py` (no se leyó el JSON completo). Todas las cifras son medianas salvo que se indique otra cosa.

## 0. Calidad de los datos (leer antes que nada)

1. **El modelo coincide con el grupo.** 49 de los 65 análisis son de modelos Lite (18 de gemini-3.1-flash-lite, 21 de 3.5-flash-lite y 10 de flash-lite-latest). **Los 12 vídeos de control son Lite**, y en el top-15 por x solo hay 3 Lite. Los análisis no Lite anotan más de todo: 8 secciones frente a 7, 4 técnicas frente a 3, 3 giros frente a 2 y un 81 % con sección "giro" frente al 67 %. Por eso, cualquier "los mejores outliers tienen más X" puede deberse al modelo. Ejemplo: la correlación de Spearman entre x y técnicas/min es 0,33 en total, pero baja a 0,20 si solo se miran los Lite.
2. **Tiempos corruptos en 48 de 65 vídeos** (38 Lite y 10 no Lite). En esos vídeos, algún `t_inicio_s` o `t_s` cae después del final del vídeo, hasta 1,64 veces su duración. Causa casi segura: el modelo escribió MM:SS como si fueran segundos ("5:30" pasa a 530). De los valores ≥100 en esos vídeos, el 95 % (361 de 379) tiene los dos últimos dígitos por debajo de 60; en los vídeos sanos es el 76 %. Corregí esos tiempos con (t//100)·60 + t%100 y después de la corrección solo 3 vídeos siguen pasándose del final. **Cualquier informe anterior que use tiempos absolutos de `guion` sin corregir está sesgado.**
3. **`texto_literal` no siempre es literal.** En el vídeo con x210 (EN) el gancho aparece traducido al español. No sirve para analizar el texto palabra a palabra sin revisarlo.
4. **Las técnicas de retención están muy poco anotadas.** Hay una mediana de 3 técnicas por vídeo (rango 2-8), unas 0,33 por minuto, con huecos de más de 3 minutos sin ninguna técnica en el 91 % de los vídeos. Esto refleja el límite de lo que anota el modelo, no la densidad real del guion. **No hay base para fijar una "densidad objetivo"** de técnicas por minuto.

## OBSERVADO

### Tabla resumen (tiempos corregidos)

| Métrica | Todos (65) | Outliers (53) | Control (12) | Top-15 x | ES (25) | EN (40) |
|---|---|---|---|---|---|---|
| Duración (min) | 10,1 | 10,1 | 9,9 | 9,0 | 13,2 | 9,0 |
| Fin del gancho, `t_fin_s` (s) | 10 | 10 | 11 | 10 | 10 | 10 |
| Inicio de la 2.ª sección (s) | 36 | 36 | 39,5 | 30 | 50 | 26,5 |
| % con 2.ª sección antes de 30 s | 45 % | 47 % | 33 % | 53 % | 24 % | 58 % |
| Primera técnica de retención (s) | 18 | 17 | 26,5 | 14 | 48 | 15 |
| N.º de secciones | 7 | 7 | 6,5 | 8 | 7 | 7 |
| Técnicas por vídeo | 3 | 3 | 3 | 4 | 3 | 3 |
| Técnicas/min | 0,33 | 0,33 | 0,32 | 0,44 | 0,27 | 0,35 |
| Giros por vídeo | 3 | 3 | 2,5 | 3 | 2 | 3 |
| Giros/min | 0,23 | 0,23 | 0,21 | 0,35 | 0,20 | 0,29 |
| Minuto del primer giro | 3,0 | 3,2 | 2,1 | 1,8 | 3,7 | 2,5 |
| Posición de la sección "giro" (fracción del vídeo) | 0,39 (n=46) | 0,36 (n=37) | 0,55 (n=9) | 0,45 | 0,40 | 0,38 |
| Posición del clímax (fracción del vídeo) | 0,66 | 0,66 | 0,63 | 0,69 | 0,68 | 0,63 |
| Análisis Lite | 49 | 37 | 12 | 3 | 19 | 30 |

Correlaciones de Spearman con x (n=65): técnicas/min 0,33 (solo Lite: 0,20); giros 0,05; secciones 0,14; duración del gancho 0,05; minuto del primer giro −0,15; duración del vídeo −0,21 (solo Lite: −0,26). Todas son débiles.

### Ganchos

- **Tipo de gancho:**
  - Outliers: pregunta_hipotetica 23 de 53 (43 %) e in_media_res 15 (28 %).
  - Control: in_media_res 7 de 12 (58 %) y pregunta_hipotetica 3 (25 %).
  - Top-15: 9 de 15 con pregunta.
  - ES: in_media_res 11 de 25 y pregunta 5. EN: pregunta 21 de 40 e in_media_res 11.
- **Duración:** el gancho dura unos 10 s en todos los grupos, así que no distingue nada. Hablar en 2.ª persona tampoco distingue (28 de 53 outliers y 10 de 12 controles).
- **Ganchos de los mejores outliers:**
  - x210 · What If Effect (6 s): "What if, the second you're born, you were the smartest mind ever?" (texto guardado traducido al español). Una pregunta y el contador de edad empieza a los 33 s.
  - x134 · What If Calculated (5 s): "What if a black hole appeared over your city?". Contador en el segundo 0 y la sección "contexto" empieza en el segundo 5.
  - x81 · What If Animations (3 s): "You can't stop shrinking." Contador en el segundo 0 y la escalada empieza a los 15 s.
  - x80 · What if City (23 s, in media res): "It's 5:00 in the morning. Your alarm goes off. Everyone… is asleep… And you get up anyway. Because today is day one of a secret plan."
  - x56 · Minute Zero (10 s): "What if you sped up and couldn't stop?". Hay un flash del final cósmico antes de volver al barrio, y el contador de velocidad empieza a los 6 s.
  - x54 · Primer Nivel (ES, 14 s, cifra extrema): "Mi mejor amigo me quería un 3%. Mi perro, 100. Y la chica que llevaba 3 años haciéndome la vida imposible, 97… ninguno de esos números me dolió tanto como el que vi esa noche en el espejo." Tres cifras concretas, una incongruencia y un bucle abierto.
  - x45 · What If Sim (4 s): "In 7 minutes, this is Earth." Enseña el final y pone un plazo.
  - x41 · Simetría Rota (ES, 20 s): "Imagina que empiezas a encogerte. Primero… Después… Más abajo… Y al final del viaje, empiezas a atravesar paredes… Nada de esto es fantasía." Es un índice del viaje en forma de escalera, más una frase de credibilidad.
  - x26 · Escenario Oscuro (ES, 16 s): "Día uno. A las 3:12 de la madrugada, una IA termina una tarea que nadie le pidió… solo envía un correo. 364 días después, ningún gobierno… puede apagarla." Une el origen trivial con el final en la misma frase.
- **Contraste con los controles** (Lite, x≈1): los ganchos son igual de cortos (12-35 s) y en 2.ª persona, pero no enseñan el destino ni lo cuantifican. Ejemplos: "Day 1. You're riding the blade of the tallest wind turbine…", "You're running late for class…" (35 s, sin premisa explícita).

### Estructura

- **Esqueleto casi universal:** gancho → contexto (78 %) → escalada ×2-5 (152 secciones de escalada en total) → giro (71 %) → clímax (95 %, a ~66 % del vídeo) → resolución → CTA (34 %, al 97 %).
- **Diferencias entre grupos:** son pequeñas y se confunden con el modelo usado. El top-15 tiene 8 secciones y más escaladas: 45 secciones de escalada en 15 vídeos, unas 3 por vídeo, frente a 2,3 en el conjunto.
- **Premisa de escalada continua:** títulos con "couldn't stop", "every second", "forever" o "minute by minute", o con días o años en el título. La tienen 22 de 53 outliers (mediana x17) y 3 de 12 controles. Está concentrada por canal: Minute Zero tiene 5 vídeos, y uno de ellos es control con x1,15 y la misma fórmula. "Couldn't stop": 8 vídeos, con x de 80,8 / 56,2 / 47,2 / 44,9 / 21,2 / 14,9 / 9,8 / 1,15.
- **Contador creciente** (HUD de velocidad, edad, día o tamaño): aparece en el 51 % de los outliers y en el 67 % de los controles. Es una convención del nicho, no algo que diferencie.

### Transiciones

Hay tres familias dominantes:
1. Cartelas o saltos temporales: "Día 3, Día 7…", "Esa misma noche…", "El miércoles, tercer día…".
2. Progresión de un HUD o contador que marca el cambio de etapa.
3. Zoom o paneo continuo sin cortes (encogerse, velocidad).

Los textos son libres y no se contaron frecuencias fiables.

### Finales

- **Outliers:** conclusion_reflexiva 29 de 53 (55 %), cliffhanger_parte2 7 (13 %), loop 6, CTA 5, abierto 4, giro 2.
- **Control:** conclusion_reflexiva 5 de 12, cliffhanger_parte2 3 (25 %), CTA 2.
- **Top-15:** 11 de 15 con conclusion_reflexiva.
- **Loop:** EN 7 y ES 0.

### Español frente a inglés

Comparados con los EN, los vídeos ES:
- son más largos (13,2 frente a 9,0 min);
- alargan la apertura (2.ª sección a los 50 s frente a 26,5 s; solo el 24 % pasa a la 2.ª sección antes de 30 s, frente al 58 %);
- ponen la primera técnica más tarde (48 s frente a 15 s);
- tienen menos giros por minuto (0,20 frente a 0,29);
- en los outliers ES, el primer giro llega en el minuto 5,7, frente al 2,8 en EN.

Tienen más pregunta_al_espectador y bucle_abierto, y menos contador.
**Ojo:** solo hay 4 controles ES, así que no se puede comparar outlier frente a control dentro de ES.

## HIPÓTESIS

1. **El gancho que enseña o cuantifica el destino supera a la simple escena in media res.** Ejemplos: "In 7 minutes, this is Earth"; la frase que une el día 1 con el día 364; tres porcentajes. La evidencia: in_media_res es el 58 % de los controles frente al 28 % de los outliers, y los mejores ganchos anticipan el final. Confianza **media-baja** (n de control = 12, todo Lite). Cómo probarlo: el mismo guion con dos ganchos de unos 10 s, (a) escena y (b) escena + destino cuantificado; comparar la retención a los 30 s en YouTube Studio en 3 o más pares.
2. **Salir de la introducción antes de 30 s y meter un contador o técnica antes de 15 s ayuda.** La evidencia: el top-15 pasa a la 2.ª sección en 30 s y pone la primera técnica en 14 s; los controles tardan 39,5 s y 26,5 s; ES tarda 50 s y 48 s. Confianza **baja**: los tiempos venían corruptos (los corregí) y el patrón está confundido con el modelo. Cómo probarlo: en ES, publicar versiones con el contexto recortado a 20 s o menos y comparar la caída en 0-60 s.
3. **La premisa de escalada continua ("…y no podías parar", "cada segundo", "día 1 → día 365") es el motor del nicho.** Evidencia: 22 de 53 outliers (mediana x17) frente a 3 de 12 controles. Confianza **media** como palanca de título y premisa, **baja** como garantía: Minute Zero tiene un control con x1,15 con la misma fórmula. Cómo probarlo: una serie de 3 vídeos ES con esta fórmula frente a 3 de premisa estática, todos con el mismo estilo.
4. **El primer giro debe llegar hacia el 35-40 % del vídeo** (outliers 0,36 frente a control 0,55, con n=37 y n=9). Confianza **baja**. Cómo probarlo: anotar a mano 10 guiones propios y ajenos y repetir la medición con un modelo no Lite.
5. **En ES hay hueco para finales en loop o con cliffhanger hacia el siguiente vídeo** (0 loops en ES, 7 en EN). Pero los outliers cierran mayoritariamente con conclusión reflexiva (55 %) y los controles usan más cliffhanger de parte 2 (25 %). Confianza **baja**. Cómo probarlo: un test A/B de final en 2 vídeos, midiendo el porcentaje de "end screen" y la retención del último 10 %.
6. **Una densidad de técnicas mayor (0,44/min en el top-15) no está demostrada:** desaparece casi por completo al controlar por el modelo. Confianza **baja**. No conviene usarla como objetivo hasta reanalizar.

## Análisis que faltan

- Reanalizar con un modelo no Lite los **12 controles** y los **outliers Lite del top-20**: los de x143, x134, x81, x19, x15, x14 y x13 (What if | Science Questions, What If Calculated, What If Animations, What would happen?, Minute Zero "Car", Simulation exe, Just Imagine if).
- Añadir controles ES (ahora hay 4) de los mismos canales que los outliers ES.
- Corregir el prompt o el parser para que los tiempos salgan en segundos enteros (o normalizar MM:SS), y exigir que `texto_literal` vaya en el idioma original.
