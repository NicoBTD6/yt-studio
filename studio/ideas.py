"""Generador de ideas originales a partir del digest de patrones."""
import json

from . import db, gemini, prompts

DEFAULT_CONSTRAINTS = ("Vídeos largos (8-20 min) en español neutro; producción viable con animación 3D/2D "
                       "estilizada y narración TTS o texto en pantalla; temas evergreen o con pico de búsqueda; "
                       "sin política partidista ni contenido sensible.")


def existing_titles(con):
    return [r[0] for r in con.execute("SELECT title FROM ideas")]


def add(con, ideas, niche=None):
    n = 0
    for i in ideas:
        con.execute("INSERT INTO ideas(niche,title,series,json,created_at) VALUES(?,?,?,?,?)",
                    (niche, i.get("titulo"), i.get("serie"), json.dumps(i, ensure_ascii=False), db.now()))
        n += 1
    con.commit()
    return n


def generate(con, digest, n=10, niche=None, constraints=None):
    ex = existing_titles(con)
    res, model, _ = gemini.generate([{"text": prompts.IDEAS.format(
        digest=json.dumps(digest, ensure_ascii=False)[:30000], constraints=constraints or DEFAULT_CONSTRAINTS,
        existing=json.dumps(ex[-200:], ensure_ascii=False), n=n)}], media_res=None, temperature=1.0, cache=False)
    ideas = res.get("ideas", res if isinstance(res, list) else [])
    add(con, ideas, niche)
    return ideas, model
