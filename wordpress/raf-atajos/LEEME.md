# RAF Atajos

Siete ayudas para llegar antes al producto. No modifica nada guardado.

- **Modelos arriba**: en las guías de `datos.json` cuyo primer botón de Amazon queda lejos, un recuadro tras la cabecera con hasta 4 modelos de la propia guía, solo los que tienen oferta.
- **Parecida con oferta**: bajo el botón de un producto que no está en `ofertas_recetas.json` (tesla-telegram), el modelo más parecido que sí está: mismo tipo, litros cercanos y, a igualdad, la misma marca. Si los datos tienen más de dos días, no sale nada.
- **¿Estrenas freidora?**: del 25 de diciembre al 31 de enero, tras los pasos de cada receta.
- **Rebajas** (1.1.0): del 25 de diciembre al 31 de enero, la portada enlaza la guía de rebajas encima de las ofertas.
- **Tablas**: en guías y análisis se deslizan dentro de su hueco en el móvil.
- **Aviso de afiliado** (1.2.0): arriba, antes del primer enlace a Amazon, en entradas y páginas; en la portada, encima de las ofertas.
- **Botones** (1.2.0): en las guías con dos productos o más, «Ver <modelo> en Amazon»; los nombres salen de `datos.json`.

`datos.json` lo crea `python generar.py` con lo publicado. Repetirlo cuando haya guías o análisis nuevos, revisar los nombres y subir la versión.

Clics: posiciones `atajo-guia` y `atajo-parecida`. Deshacer: desactivar el plugin.
