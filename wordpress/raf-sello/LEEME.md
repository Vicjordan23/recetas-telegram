# RAF Sello

Plugin de WordPress para recetasdeairfryer.com. Amazon Afiliados (licencia, 2.i) pide la fecha y la hora junto a los precios si se consultan menos de una vez por hora, y su declaración.

- La fecha y la hora (`f` y `h`) salen de `ofertas_recetas.json` de tesla-telegram. Solo se enseñan si todos los precios del grupo coinciden con ese archivo; si no, dice que pueden haber cambiado.
- Usa las tarjetas `raf2-grid` y `raf2-precio` de RAF Chollo. Si cambian, el sello deja de salir y la web sigue igual.
- Desde la 1.1.0 cambia la cuenta atrás de RAF Chollo («solo valen hoy · terminan en…») por «Ofertas revisadas hoy», porque Amazon no asegura que acaben hoy (decidido por vic el 23/12/2026).
- Para quitarlo: WordPress › Plugins › desactivar «RAF Sello».
