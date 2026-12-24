# RAF Fichas

Recuadros de datos de las recetas («Dato rápido de cocción», «Lo que dicen las tres fuentes», «Si algo sale mal»…) con el estilo de la portada: borde y cabecera granate `#7c1d14`, filete dorado `#d9a441`, títulos en Fraunces y texto en Nunito (las dos fuentes las carga RAF Chollo).

- Sale en las entradas de las categorías de «Recetas» y en las que llevan un `raf-temperature-card`. No sale en el resto de guías ni en las opiniones: se decide en `rafich_toca()`.
- Las recetas nuevas lo cogen solas: no hay que cambiar su HTML.
- Si el título va pegado a la tabla, pasa a ser la cabecera del recuadro. Si hay un párrafo en medio, se queda como título normal.
- En el móvil (≤600 px) cada fila de una tabla de 3 columnas o más es una ficha con el nombre de la columna al lado (`data-col`).
- Deshacer: desactivar el plugin. No modifica nada guardado. Al activarlo o quitarlo vacía solo la caché de LiteSpeed.
- Prefijo propio `rafich`: `raff` es de RAF Fotos y activar los dos con el mismo da error 500.
