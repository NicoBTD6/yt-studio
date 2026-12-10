"""Sistema de producción: convierte una idea en un proyecto de vídeo completo.

projects/<slug>/
  00_brief.json        idea + restricciones del canal
  01_investigacion.md  (Gemini con búsqueda de Google, con fuentes)
  02_concepto.md  03_guion.md  04_escenas.json  05_storyboard.md
  06_instrucciones_visuales.md  07_direccion_voz.md  08_musica_sfx.md
  09_plan_edicion.md  10_titulo_miniatura.md

Cada paso lee el brief y los pasos anteriores. Se puede generar con Gemini
(`studio project build`, barato en tokens de Claude) o escribir/refinar con el
subagente production-director. Ningún paso se sobreescribe sin --force.
"""
import json
import re
import unicodedata

from . import db, gemini
from .config import PROJECTS

STEPS = [
    ("01_investigacion.md", "Investigación del tema",
     "Investiga el tema con datos reales y verificables (usa la búsqueda). Incluye: hechos clave con cifras, "
     "escala y comparaciones útiles para visualizar, curiosidades sorprendentes, errores comunes a evitar, "
     "y una lista de FUENTES con URL. Marca lo especulativo como especulativo."),
    ("02_concepto.md", "Creación del concepto",
     "Define: premisa en una frase, promesa al espectador, punto de vista (narrador / segunda persona / personaje), "
     "arco de escalada en 5-8 etapas, giro final, tono, público objetivo y por qué es original frente al nicho."),
    ("03_guion.md", "Guion completo",
     "Escribe el guion COMPLETO de narración en español, listo para locutar, con la duración objetivo "
     "(~140-155 palabras/min). Gancho en los primeros 15 s, bucles abiertos cada 60-90 s, escalada continua, "
     "giro y final. Marca [PAUSA], *énfasis* y secciones con ## y tiempo estimado."),
    ("04_escenas.json", "División en escenas",
     "Divide el guion en escenas. Devuelve JSON: {\"escenas\": [{\"n\":1,\"t_inicio_s\":0,\"t_fin_s\":0,"
     "\"texto_narracion\":\"\",\"objetivo\":\"\",\"planos\":[{\"dur_s\":0,\"descripcion\":\"\"}]}]}. "
     "Un plano cada 2-5 s."),
    ("05_storyboard.md", "Storyboard",
     "Storyboard por escena y plano: encuadre, composición, acción, cámara, texto en pantalla, transición de salida."),
    ("06_instrucciones_visuales.md", "Instrucciones visuales por escena",
     "Instrucciones de producción por escena: estilo de animación, modelos/personajes, escenario, iluminación, paleta, "
     "efectos, cómo representar conceptos abstractos, y un prompt listo para herramientas de generación/3D."),
    ("07_direccion_voz.md", "Dirección de voz y narración",
     "Dirección de locución: tipo de voz, tono, personalidad, velocidad por sección, pausas, énfasis y emoción, "
     "con el guion anotado. Incluye un bloque listo para TTS (perfil de audio + notas del director)."),
    ("08_musica_sfx.md", "Música y efectos de sonido",
     "Plan de música (estilo, tempo, cambios por sección) y lista de SFX con tiempo y descripción. "
     "Solo música/efectos libres de derechos o originales; sugiere fuentes legales."),
    ("09_plan_edicion.md", "Plan de edición",
     "Plan de montaje: duración de planos por sección, cortes/min objetivo, zooms y movimientos, transiciones, "
     "textos/gráficos, ritmo, técnicas anti-repetición y checklist de retención."),
    ("10_titulo_miniatura.md", "Título y miniatura",
     "Propón 10 títulos (marca los 3 mejores y por qué), 3 conceptos de miniatura detallados (composición, texto <=4 palabras, "
     "colores, punto focal) y coherencia título-miniatura-contenido. Incluye descripción y capítulos."),
]


def slugify(s):
    s = unicodedata.normalize("NFKD", s).encode("ascii", "ignore").decode().lower()
    return re.sub(r"[^a-z0-9]+", "-", s).strip("-")[:60]


def new_project(con, idea_id=None, title=None, brief=None):
    idea = {}
    if idea_id:
        r = con.execute("SELECT * FROM ideas WHERE id=?", (idea_id,)).fetchone()
        if not r:
            raise SystemExit(f"No existe la idea {idea_id}")
        idea = json.loads(r["json"])
        title = title or r["title"]
    slug = slugify(title)
    d = PROJECTS / slug
    d.mkdir(parents=True, exist_ok=True)
    b = {"titulo": title, "idea": idea, "canal": brief or {}}
    (d / "00_brief.json").write_text(json.dumps(b, ensure_ascii=False, indent=1))
    con.execute("INSERT OR REPLACE INTO projects VALUES(?,?,?,?,?)", (slug, idea_id, title, "brief", db.now()))
    if idea_id:
        con.execute("UPDATE ideas SET status='en_produccion' WHERE id=?", (idea_id,))
    con.commit()
    return d


def build(con, slug, only=None, force=False):
    d = PROJECTS / slug
    brief = (d / "00_brief.json").read_text()
    done = []
    for fname, name, task in STEPS:
        if only and not fname.startswith(only):
            continue
        f = d / fname
        if f.exists() and not force:
            continue
        prev = ""
        for pf, _, _ in STEPS:
            if pf == fname:
                break
            if (d / pf).exists():
                txt = (d / pf).read_text()
                # el guion entero solo hace falta para pasos de 03 en adelante; recorta el resto
                prev += f"\n\n### {pf}\n" + (txt if pf.startswith(("02", "03", "04")) else txt[:6000])
        prompt = (f"Eres el director de producción de un canal de YouTube en español de vídeos largos "
                  f"(escenarios hipotéticos, ciencia, historia, storytelling visual).\nPASO: {name}\nTAREA: {task}\n"
                  f"BRIEF:\n{brief}\nTRABAJO PREVIO:{prev or ' (ninguno)'}\n"
                  f"Escribe en español. Sé concreto y accionable.")
        is_json = fname.endswith(".json")
        tools = [{"google_search": {}}] if fname.startswith("01") else None
        try:
            res, model, _ = gemini.generate([{"text": prompt}], as_json=is_json, media_res=None, tools=tools)
        except gemini.QuotaExhausted as e:
            raise SystemExit(f"PARADO en {fname}: {e}")
        except gemini.GeminiError:
            if not tools:
                raise
            # la búsqueda web tiene su propia cuota: sin ella, se marca para verificar a mano
            res, model, _ = gemini.generate([{"text": prompt + "\n(No hay búsqueda web disponible: marca cada dato con [VERIFICAR] "
                                              "y propone fuentes donde comprobarlo.)"}], as_json=False, media_res=None)
            res = "> ⚠️ Generado SIN búsqueda web (cuota agotada): verifica los datos marcados.\n\n" + res
        f.write_text(json.dumps(res, ensure_ascii=False, indent=1) if is_json else res)
        done.append((fname, model))
        print(f"  ✓ {fname} ({model})")
    con.execute("UPDATE projects SET status=? WHERE slug=?", ("borrador_completo" if not only else "en_curso", slug))
    con.commit()
    return done
