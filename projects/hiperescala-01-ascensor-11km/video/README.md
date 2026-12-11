# Vídeo #01: cómo se genera

Todo se hace en local, con herramientas gratuitas, sin servicios externos.

| Paso | Archivo | Qué hace |
|---|---|---|
| 1 | `narracion.py` | Lee `../guion.md` y genera la voz con **Piper**, un TTS local.<br>Voz `es_ES-davefx-medium`, licencia CC0.<br>Salida: `narracion.wav`, `timeline.json` (tiempos de cada párrafo) y `subtitulos.srt`. |
| 2 | `mezcla.py` | Añade música ambiental y efectos sintetizados con numpy (sin samples de terceros), baja la música cuando hay voz y normaliza a -14 LUFS.<br>Salida: `mezcla.wav`. |
| 3 | `episodio.html` | La escena 3D (three.js), el HUD y las tarjetas.<br>Es determinista: `window.renderAt(t)`. |
| 4 | `../../../channel/hiperescala/engine/render_video.js` | Captura la página fotograma a fotograma con Playwright y genera el vídeo con ffmpeg.<br>`--stills` hace capturas sueltas para revisar. |

El HUD reutilizable de la serie está en `channel/hiperescala/engine/hud.js`.

## Regenerar

```bash
pip install piper-tts        # una vez
# voz: https://huggingface.co/rhasspy/piper-voices (es/es_ES/davefx/medium)
python3 narracion.py /ruta/es_ES-davefx-medium.onnx
python3 mezcla.py
cd ../../../channel/hiperescala/engine
NODE_PATH=$(npm root -g) node render_video.js projects/hiperescala-01-ascensor-11km/video/episodio.html --fps 30 --out /ruta/video.mp4
ffmpeg -i /ruta/video.mp4 -i mezcla.wav -c:v copy -c:a aac -b:a 192k -shortest final.mp4
```

Para ir más rápido, el render se puede partir en tramos con `--from` y `--to` y luego unirlos con `ffmpeg -f concat`.

## Cambiar la voz

Si grabas tu propia voz:
1. Sustituye `narracion.wav` por tu grabación.
2. Ajusta los tiempos de `timeline.json`: un `start` y un `end` por párrafo.

La animación se sincroniza sola con esos tiempos.
