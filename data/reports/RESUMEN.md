# Resumen ejecutivo: nicho "¿Qué pasaría si...?" (10-dic-2026)

**Muestra:** 76 canales (45 EN, 31 ES) y 539 vídeos en la base de datos. **65 vídeos analizados viendo y escuchando** con Gemini (53 outliers x≥2 y 12 de control x≈1; 25 ES, 40 EN).
Informes detallados: `patrones_what-if.md`, `what-if_script-analyst.md`, `what-if_voice-analyst.md`, `what-if_editing-analyst.md`, `what-if_thumbnail-analyst.md`, `what-if_ideas.md` e `informe_what-if.md` (fichas de los 65 vídeos).

## ⚠️ Fiabilidad de los datos
- 49 de los 65 análisis los hizo un modelo **Lite** de Gemini (se agotó la cuota diaria de los modelos completos), **incluidos los 12 de control**. Los Lite fallan sobre todo en voz y edición. Por eso las comparaciones outlier/control están parcialmente confundidas por el modelo. Solución ya integrada: `python3 -m studio analyze --upgrade` (reanaliza con modelo completo cuando hay cuota).
- Se corrigieron 355 tiempos mal escritos (MM:SS leído como segundos).
- ~~Unos 40 canales tenían solo sus vídeos recientes~~ → **resuelto el mismo día con la YouTube Data API (`backfill`)**: ahora hay 4.136 vídeos con vistas, likes, comentarios y fechas exactas, y títulos en su idioma original. Las cifras de x de este resumen se calcularon antes del backfill; las actualizadas están en `patrones_what-if.md` e `informe_what-if.md`.
- 1/3 de los títulos de canales en español llegan autotraducidos al inglés desde la fuente de datos.
- "x" = vistas / mediana del canal. Todo lo de abajo es **correlación**.

## OBSERVADO (datos)
| | Outliers (n=53) | Control (n=12) |
|---|---|---|
| Duración mediana | 10,1 min | 9,9 min |
| Gancho "in media res" | 28 % | 58-64 % |
| Gancho con pregunta hipotética / destino cuantificado | 43 % | 27 % |
| Paso a la 2.ª sección | ~30 s (top-15) | ~40 s |
| Primera técnica de retención/contador | ~14 s (top-15) | ~27 s |
| Primer giro (posición relativa) | 36 % del vídeo | 55 % |
| Cifra concreta en la miniatura | 60 % | 33 % |
| Final "cliffhanger parte 2" | 13 % | 25 % |

- **Estilos:** 2D stickman/vectorial 40 %, 3D low-poly 32 %. Entre los x≥10, el 3D low-poly "tipo simulador" llega al 50 %. En español solo 3 de 25 vídeos son 3D low-poly.
- **HUD/contador:** está en el 88 % de los vídeos (también en los controles). Es un requisito para entrar, no una ventaja. Un HUD persistente en las esquinas aparece en el 50 % de los x≥10, y solo 2 de 25 vídeos ES lo usan.
- **Cortes en el gancho:** los x≥10 cortan menos (≈10/min) que el resto (≈18/min). Pero depende del canal: Minute Zero hace un plano continuo y el cambio constante lo pone el HUD.
- **Voz:** masculina en el 94 % (100 % en ES). Música de fondo en el 100 %. ES usa un narrador cálido y cómplice; EN, un narrador calmado y omnisciente. Sin voz solo funciona en EN, en formato POV con texto.
- **Títulos:** con número o lapso de tiempo rinden ×1,3-1,65 dentro del mismo canal. Ni la longitud ni empezar por "What if" diferencian. En ES el cuartil superior usa títulos más cortos (9,7 frente a 11,1 palabras).
- **ES vs EN:** los vídeos ES son más largos (13,2 frente a 9,0 min), con una apertura más lenta (2.ª sección a los 50 s frente a <30 s) y el primer giro más tarde (min 5,7 frente a 2,8).

## HIPÓTESIS (para probar, no hechos)
1. Cuantificar el destino en el gancho ("En 7 minutos, esto es la Tierra") retiene más que abrir en mitad de la acción. *Confianza media.*
2. Una escalada continua con contador ("cada día", "y no podías parar") tiene un techo enorme pero mucha varianza (mediana x≈0,7 y picos x56). Hay que lanzarla como **serie**, no como vídeo suelto. *Media.*
3. En español hay un hueco en 3D low-poly con HUD persistente y en ciencia/escala/espacio. *Media-baja* (pocos canales EN concentran el éxito).
4. Una cifra o un contraste de dos cifras en la miniatura ("3 % · 97 %") sube el CTR. *Media.*
5. Una apertura ES más rápida (2.ª sección antes de 30 s y primer giro antes del 40 %) mejoraría la retención frente a la competencia ES. *Media.*

## Premisas saturadas
"Volver al kínder con la mente de...", "IQ infinito", "esposado con tu crush". Siguen dando picos, pero hay mucha competencia en ES.

## Próximos pasos recomendados
1. **Mañana (con la cuota renovada):** `python3 -m studio analyze --upgrade --shard 1/3` (… 2/3, 3/3) para rehacer con modelo completo los 49 análisis Lite. Después, `patterns --hypotheses` y `report`.
2. ✅ Hecho: clave de YouTube Data API activa. Para el crecimiento real, ejecuta `python3 -m studio refresh` de vez en cuando (guarda instantáneas).
4. Producir 1-2 ideas de la serie de escalada y medir CTR y retención como experimento.
