# RAF Complementos

Plugin de WordPress para recetasdeairfryer.com. RAF Chollo rellenaba «Lo que necesitas para esta receta» con freidoras y tostadoras; este plugin pone ahí los accesorios que enlaza la propia receta (y, si faltan, papel, aceitera, pinzas o molde).

- Precios y fotos: `ofertas_recetas.json` de tesla-telegram, solo si son de hoy. Si no, la tarjeta sale sin precio.
- Un accesorio nuevo se añade en `rafc_catalogo()`.
- Si RAF Chollo cambia su HTML, este plugin no toca nada.
- Para quitarlo: WordPress › Plugins › desactivar «RAF Complementos». Para actualizarlo: comprimir esta carpeta en un ZIP y subirlo.
- 1.1.0 (23/12/2026): `rafc_fijos()` fija a mano los accesorios de una receta (por slug) y, con `tras_lista`, baja las tarjetas debajo del apartado «Lo que necesitas» del texto. Para volver a lo automático, borrar su línea.
- 1.3.0 (28/12/2026): el bloque «Ofertas de hoy» del final de las recetas (freidoras) pasa a ser «Accesorios para tu freidora»: hasta 4 que no salgan ya arriba, primero los más rebajados. No toca guías, análisis, olla lenta ni Ninja Creami. Clics: posición `accesorios-abajo`.
