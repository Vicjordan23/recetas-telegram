# RAF Cocina

Plugin de recetasdeairfryer.com. Actúa solo en entradas con pasos (`class="raf-step"`) y no toca el contenido guardado: al desactivarlo, todo vuelve a como estaba.

- **Mi freidora**: el modelo se guarda en el navegador del lector (`raf_mi_freidora`), no en el servidor. `modelos.json` = `[slug del análisis, nombre, litros, tipo]`; tipos: `una`, `doble` (dos cajones), `flex` (con divisor), `horno`. Los litros salen de los análisis de la web.
- **Tandas y minutos**: estimación propia por litros y tipo (`caben()` y `mirar()` en `cocina.js`).
- **Accesorios**: los litros de `ACC` son los que declara cada ficha; si un accesorio se agota, se cambia ahí.
- **Modo cocina**: lee pasos, fotos y tiempos de la página. Pantalla encendida con Wake Lock; si el navegador no lo admite, no sale el aviso.
- **Minutos reales**: `POST /wp-json/raf-cocina/v1/voto`. Se guarda en `_rafk_votos` el modelo y cuántos votos tiene cada minuto; ni IP ni nada personal. Se enseñan a partir de 3 votos.
