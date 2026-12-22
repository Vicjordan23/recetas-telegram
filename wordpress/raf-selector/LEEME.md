# RAF Selector

Plugin de WordPress para recetasdeairfryer.com. Convierte `/que-freidora-de-aire-necesito/` en un selector de 5 preguntas y pone un aviso que lleva a él en las guías de compra (`rafs_es_guia()`), nunca en recetas ni en análisis de un solo modelo.

- **Modelos:** `catalogo.php`. Solo datos comprobados; lo dudoso se deja en `false` o `0` y el selector dice que no consta.
- **Puntos:** `selector.js`, funciones `puntosTamano`, `puntosUso` y `puntosSitio`.
- **Precio:** se lee cada día de `ofertas_recetas.json` (tesla-telegram) solo para filtrar por presupuesto. No se enseña ningún precio ni foto de Amazon. Un modelo sin precio ese día no se recomienda; si el archivo no es de hoy, se usa la `gama` del catálogo.
- **Etiqueta:** `freidoras002-21`. En el panel, los clics salen con posición `selector-1`, `selector-2` y `selector-barata`.
- **Quitarlo:** WordPress › Plugins › desactivar «RAF Selector». Vuelve el test de antes, porque el contenido guardado no se toca.
- **Actualizarlo:** comprimir esta carpeta en un ZIP y subirlo.
