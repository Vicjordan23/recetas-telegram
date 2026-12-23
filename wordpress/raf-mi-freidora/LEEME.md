# RAF Mi freidora

Plugin de WordPress para recetasdeairfryer.com (pedido de vic, 23/12/2026: ideas 1, 2 y 3 del Top 10).

- **Mi freidora**: panel antes de los ingredientes. El lector elige marca y modelo (`modelos.json`, 233 modelos sacados de nuestras opiniones) o pone los litros a mano. Sale cuántas raciones caben y en cuántas tandas, en qué minuto empezar a mirar y los accesorios de su medida. Se guarda en su navegador (clave `raff`).
- **Raciones −/+**: cambia todas las cantidades de cada ingrediente. Oculta el «Raciones» antiguo del tema, que solo salía en algunas recetas.
- **Modo cocina**: un paso por pantalla, cronómetros que se detectan en el texto del paso (varios a la vez, aviso a mitad para dar la vuelta) y pantalla encendida. Al final pregunta cómo quedó y ajusta los minutos de cocción ±10 % (máximo 30) en ese navegador.
- **Todo a la cesta**: debajo de las tarjetas «Lo que necesitas», un botón con todos los accesorios. El total sale solo si todas las tarjetas tienen precio de hoy.

## Normas

- Las raciones por litros son una estimación propia y así se dice. No se inventan tiempos por modelo: el primer vistazo sale del tiempo de la receta (el mínimo del intervalo, o el 80 % si solo hay uno).
- `ACCESORIOS` (mi-freidora.js) solo lleva productos cuya ficha de Amazon da la medida o el modelo. Sin dato, se dice que mida la cesta.
- Modelo nuevo: añadir una línea en `modelos.json` (`[modelo, litros, "una|doble|flex|horno", slug de la opinión]`) y subir `RAFF_VERSION`.
- Tiene que cargarse después de RAF Complementos (va por orden alfabético).
- Quitarlo: WordPress › Plugins › desactivar «RAF Mi freidora». No cambia el texto de ninguna receta.
