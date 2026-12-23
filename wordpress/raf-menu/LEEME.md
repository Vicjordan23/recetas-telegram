# RAF Menú

Plugin de recetasdeairfryer.com con dos herramientas:

- `[raf_todo_a_la_vez]`: horario para que 2 o 3 platos salgan juntos. Acepta `?platos=slug,slug`.
- `[raf_que_cocino]`: recetas ordenadas por lo que falta. Los ingredientes que reconoce están en `ingredientes.php`; los de «opcional» o «para servir» no cuentan.

El índice (`/wp-json/raf-menu/v1/recetas`) sale del contenido de las recetas, se guarda un día y se rehace al guardar una entrada. Una receta nueva entra sola si tiene pasos (`class="raf-step"`), ficha de tiempos y tarjeta de ingredientes. Lo que elige el lector se queda en su navegador.

Para quitarlo: pasar a borrador las dos páginas (enseñarían el código corto) y desactivar el plugin.
