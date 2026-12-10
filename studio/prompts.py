"""Prompts de análisis. Los campos con valores cerrados (enum) permiten agregar
estadísticas entre vídeos; los campos libres guardan el detalle cualitativo."""

FULL = """Eres un analista audiovisual experto en YouTube de divulgación, escenarios hipotéticos ("¿qué pasaría si...?"), ciencia, historia y storytelling visual.
MIRA Y ESCUCHA el vídeo completo (imagen, voz, música, efectos, texto en pantalla). No te bases en el título.
Título: "{title}" · Duración: {dur}s · Canal: {channel}

Devuelve SOLO JSON válido, en español, con esta forma exacta (usa exactamente los valores enumerados cuando se indican con |):
{{
 "resumen": "2-3 frases sobre de qué trata y cómo está contado",
 "formato": "pov_segunda_persona|narrador_explicativo|historia_personaje|documental|lista_ranking|comparacion_escala|otro",
 "guion": {{
  "gancho": {{"t_fin_s": 0, "texto_literal": "primeras frases dichas o escritas, literales", "tipo": "pregunta_hipotetica|afirmacion_impactante|in_media_res|cifra_extrema|amenaza_o_peligro|misterio|contraste|promesa|otro", "por_que_funciona": ""}},
  "planteamiento": "cómo plantea la pregunta/problema",
  "estructura": [{{"t_inicio_s": 0, "titulo": "", "funcion": "gancho|contexto|escalada|giro|climax|resolucion|cta|recap", "resumen": ""}}],
  "tecnicas_retencion": [{{"t_s": 0, "tecnica": "bucle_abierto|cuenta_atras|contador_creciente|escalada_de_apuestas|cliffhanger|pregunta_al_espectador|interrupcion_de_patron|anticipacion|revelacion_gradual|humor|otro", "ejemplo": ""}}],
  "giros_y_sorpresas": [{{"t_s": 0, "descripcion": ""}}],
  "transiciones_entre_escenas": "cómo enlaza unas secciones con otras (frases puente, preguntas, saltos temporales...)",
  "curva_de_escalada": "cómo crece la tensión/escala a lo largo del vídeo",
  "final": {{"tipo": "giro|conclusion_reflexiva|cliffhanger_parte2|loop|cta_siguiente_video|abierto", "descripcion": ""}},
  "palabras_por_minuto_estimadas": null
 }},
 "voz": {{"hay_narrador": true, "tipo": "humana|ia_tts|sin_voz|mixta|desconocido", "genero": "masculina|femenina|no_identificable|no_aplica", "idioma_acento": "", "tono": "", "personalidad": "", "velocidad": "lenta|media|rapida|variable|no_aplica", "entonacion": "", "pausas": "", "enfasis": "", "emocion": "", "relacion_con_imagen": "", "texto_en_pantalla_como_narracion": false}},
 "visual": {{"tipo_animacion": "3d_low_poly|3d_toon|3d_realista|2d_vectorial|2d_ilustrada|motion_graphics|stock_footage|imagenes_ia|video_ia|mixto|otro", "estilo_artistico": "", "personajes": "", "escenarios": "", "iluminacion": "", "paleta_colores": [""], "camara": "tipos de plano y movimientos", "transiciones": [""], "efectos": [""], "conceptos_abstractos": "cómo visualiza ideas abstractas (escalas, cifras, tiempo...)", "sincronia_narracion_imagen": "", "textos_y_hud": "tipografía, posición, función del texto en pantalla"}},
 "edicion": {{"duracion_media_plano_s": 0, "cambios_visuales_por_minuto": 0, "ritmo": "lento|medio|rapido|muy_rapido|variable", "musica": "género, intensidad, cuándo cambia", "efectos_sonido": "", "zooms_movimientos": "", "graficos_texto": "", "anti_repeticion": "qué hace para que la imagen no se vuelva repetitiva"}},
 "escena_log": [{{"t_s": 0, "visual": "", "audio_o_texto": "", "proposito": ""}}],
 "por_que_funciona_hipotesis": ["hipótesis razonadas, no hechos"],
 "debilidades": [""],
 "replicable": {{"elementos_clave": [""], "dificultad_produccion": "baja|media|alta", "herramientas_probables": [""]}}
}}
"escena_log": una entrada cada ~20-30 s cubriendo TODO el vídeo. "estructura": todas las secciones. Sé concreto y cita tiempos reales.
IMPORTANTE: todos los campos de tiempo (t_s, t_inicio_s, t_fin_s) son SEGUNDOS desde el inicio como número entero (5:30 = 330, nunca 530).
Las citas literales (texto_literal, frases) van en el IDIOMA ORIGINAL del vídeo, sin traducir; el resto del análisis en español."""

HOOK = """Analiza con precisión los primeros {secs} segundos de este vídeo de YouTube ("{title}"), fotograma a fotograma y escuchando el audio.
Devuelve SOLO JSON en español:
{{
 "cortes_s": [lista de TODOS los instantes (segundos, 1 decimal) donde hay un corte o cambio de plano claro],
 "textos_en_pantalla": [{{"t_s": 0, "texto": "literal"}}],
 "frases_dichas": [{{"t_s": 0, "texto": "literal"}}],
 "eventos_sonido": [{{"t_s": 0, "tipo": "musica_entra|musica_cambia|sfx|silencio|impacto|whoosh|otro", "descripcion": ""}}],
 "primer_fotograma": "qué se ve en el segundo 0 y por qué detiene el scroll (o no)",
 "promesa_del_video": "qué promete el gancho al espectador y en qué segundo queda clara",
 "mecanismo_del_gancho": "explicación de la técnica"
}}"""

THUMB = """Analiza esta miniatura de YouTube junto con su título: "{title}".
Contexto del contenido real del vídeo (ya analizado): {resumen}
Devuelve SOLO JSON en español:
{{
 "miniatura": {{"texto": "texto literal en la miniatura o vacío", "n_palabras_texto": 0, "colores_dominantes": [""], "contraste": "bajo|medio|alto", "composicion": "", "elementos": [""], "punto_focal": "", "personaje_o_cara": "", "emocion": "", "legible_en_movil": true, "estilo": "captura_del_video|ilustracion_dedicada|collage|texto_dominante|otro"}},
 "titulo": {{"tipo": "pregunta_what_if|pregunta_otra|afirmacion|numero_o_cifra|desafio|misterio|comparacion|otro", "n_palabras": 0, "idioma": "", "palabras_clave_emocionales": [""], "brecha_de_curiosidad": "qué pregunta deja abierta"}},
 "relacion_titulo_miniatura": "se complementan o se repiten",
 "promesa_vs_contenido": "si el vídeo cumple lo que prometen título+miniatura",
 "por_que_genera_clic_hipotesis": [""]
}}"""

PATTERN_HYPOTHESES = """Eres analista de estrategia de YouTube. Abajo tienes DATOS OBSERVADOS (agregados) de vídeos analizados del nicho "{niche}".
Redacta en español:
1) "hipotesis": lista de hipótesis sobre qué impulsa el rendimiento. Cada una con "hipotesis", "evidencia" (qué dato la apoya), "confianza" (baja|media|alta), "como_probarla" (experimento concreto). Recuerda: correlación ≠ causalidad; con muestras pequeñas la confianza debe ser baja.
2) "oportunidades": huecos o ángulos poco explotados con potencial, cada uno con "oportunidad" y "por_que".
3) "diferencias_es_en": diferencias entre mercado español e inglés si los datos lo permiten (si no, dilo).
Devuelve SOLO JSON con esas tres claves.
DATOS:
{digest}"""

IDEAS = """Eres el director creativo de un canal de YouTube en español de vídeos largos de escenarios hipotéticos, ciencia, historia y storytelling visual.
Patrones del nicho (datos observados + hipótesis):
{digest}
Restricciones del canal: {constraints}
Ideas ya existentes (no repetir): {existing}

Genera {n} ideas ORIGINALES. Inspírate en los patrones, pero NO copies títulos, guiones ni premisas concretas de vídeos existentes.
Devuelve SOLO JSON: {{"ideas": [{{
 "titulo": "", "titulos_alternativos": ["",""], "concepto": "", "gancho_inicial": "primeras 2-3 frases literales",
 "desarrollo": ["beat 1", "beat 2", "..."], "giro_o_final": "", "duracion_min": 0,
 "propuesta_visual": "", "miniatura": "", "serie": "nombre de serie posible o vacío", "episodios_serie": [""],
 "patrones_que_usa": [""], "riesgo": "", "potencial": "bajo|medio|alto"
}}]}}"""

# Se añade al prompt FULL junto con la imagen de la miniatura (una sola petición).
THUMB_ADDON = """

ADEMÁS, la IMAGEN adjunta es la miniatura del vídeo. Añade al JSON la clave "miniatura_titulo" con esta forma:
{
 "miniatura": {"texto": "", "n_palabras_texto": 0, "colores_dominantes": [""], "contraste": "bajo|medio|alto", "composicion": "", "elementos": [""], "punto_focal": "", "personaje_o_cara": "", "emocion": "", "legible_en_movil": true, "estilo": "captura_del_video|ilustracion_dedicada|collage|texto_dominante|otro"},
 "titulo": {"tipo": "pregunta_what_if|pregunta_otra|afirmacion|numero_o_cifra|desafio|misterio|comparacion|otro", "n_palabras": 0, "idioma": "", "palabras_clave_emocionales": [""], "brecha_de_curiosidad": ""},
 "relacion_titulo_miniatura": "", "promesa_vs_contenido": "", "por_que_genera_clic_hipotesis": [""]
}"""
