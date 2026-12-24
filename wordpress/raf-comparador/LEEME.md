# RAF Comparador

Página `/comparador-freidoras-de-aire/` con el código corto `[raf_comparador]`: dos o tres freidoras, una al lado de otra.

- `modelos.json` lo crea `python generar.py` leyendo las fichas de los análisis publicados. Repetirlo cuando haya análisis nuevos (primero tienen que estar en `modelos.json` de RAF Cocina) y subir la versión del plugin.
- Lo que la ficha no dice, o dice de dos maneras, queda vacío y sale como «Sin confirmar».
- Pone un enlace al comparador en cada análisis y en las guías «A contra B», solo si la página está publicada.
- Deshacer: desactivar el plugin y pasar la página a borrador.
