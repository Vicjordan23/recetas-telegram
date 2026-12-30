# Publicación automática de recetasdeairfryer.com en Telegram y Facebook

Copia el sistema del canal Tesla (`Proyectos/telegram-tesla/`), pero el contenido son los mensajes de `mensajes.txt`
(copia de `Proyectos/whatsapp-mensajes.txt`).

- `mensajes.py`: lee los bloques `━━━ N · TIPO ━━━`, saca el enlace y elige el mensaje de cada franja de 30 min
  (lista barajada con semilla 2026; no se repite hasta acabar la vuelta; Telegram y Facebook comparten franja).
- `publicar_telegram.py`: cada 30 min, 08:00-23:30 (hora de Madrid). Texto del mensaje + vista previa del enlace + botón «Leer en la web».
- `publicar_facebook.py`: 5 al día (`0 9,12,16,19,22 * * *`). Texto sin el enlace + `link` (tarjeta con foto).
- Flujos en `.github/workflows/` (solo `workflow_dispatch`); los dispara **cron-job.org** con POST a
  `https://api.github.com/repos/<usuario>/<repo>/actions/workflows/<flujo>.yml/dispatches` y cuerpo `{"ref":"main"}`.
- Secretos del repo: `TELEGRAM_BOT_TOKEN`, `TELEGRAM_CHAT_ID`, `FB_PAGE_TOKEN` (token de la página «Recetas de airfryer»; `FB_PAGE_ID` va fijo a `me`).

## Cada vez que se añada un mensaje a WhatsApp
Copiar `Proyectos/whatsapp-mensajes.txt` sobre `mensajes.txt` y subirlo al repo (commit + push).

## Pruebas locales (no envían nada)
`python publicar_telegram.py --prueba --forzar` y `python publicar_facebook.py --prueba --forzar`

## Botón «Ver en Amazon.es» (desde 25/11/2026)
Los mensajes de tipo REVIEW llevan un segundo botón que abre el producto en Amazon con la etiqueta `freidorastelegram-21`. El ASIN sale de `asin_map.json` (URL de la reseña -> ASIN). Tras publicar reseñas nuevas: `python generar_asin_map.py` y subir `asin_map.json` (commit + push).

## Alternancia reseñas / resto (desde 30/11/2026, solo Telegram)
En punto sale una reseña con botón «Ver en Amazon.es» (arriba) y aviso de enlace de afiliado; a y media, recetas, guías, comparativas, etc. (`elegir_telegram` en `mensajes.py`). Facebook sigue eligiendo al azar entre todo.

## Mejoras en entradas ya publicadas (desde 22/12/2026)
`mejoras_recetas.py` y el flujo «Mejoras en entradas publicadas» (solo a mano): apartado de opiniones con fuentes en los análisis (`mejoras/opiniones/`), bloque «Lo que necesitas» en las recetas (`mejoras/accesorios.json`) cambio del papel sin existencias y apartados nuevos en las guías de compra (`mejoras/guias/`, preparados por los agentes de Muse). Repetirlo no duplica nada. Cada ejecución guarda un respaldo de 90 días; para deshacerla, modo `restaurar` con su número.

## Boletín semanal (desde 30/12/2026)
`boletin.py` y el flujo «Boletín semanal»: los viernes dejan programado para el sábado a las 9:00 el menú de la semana, que Jetpack manda por correo. Se enciende y se apaga publicando o pasando a borrador la página `/menu-semanal-por-correo/`. Detalles en `wordpress/raf-boletin/LEEME.md`.
