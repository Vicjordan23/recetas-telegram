# RAF Nutrición

- **Recetas**: recuadro «Calorías por ración» detrás de los pasos y `nutrition` en los datos Recipe para Google.
- **Listas**: `[raf_objetivo tipo="proteina|hidratos|ligeras"]`. El texto de sus tres páginas está en `paginas/<slug>.html`; hay que crearlas en WordPress. Sus enlaces salen solos en el menú lateral cuando están publicadas.
- **Menú semanal** (`/menu-semanal-freidora-de-aire/`): cambia el programa de la página al mostrarla. Añade calorías, filtro por objetivo y unas 50 recetas, y arregla el botón de imprimir (compartía `id` con la hoja).

Datos: `python generar.py CARPETA_USDA --ver` rehace `nutricion.json` y `menu.json`. Hay que repetirlo al publicar recetas o cambiar sus ingredientes, y repasar lo que enseña `--ver`. Las correcciones a mano van en `ajustes.py`.

`menu.json` incluye las recetas de `recetas_nuevas/`: publícalas antes de activar el plugin, o el menú enlazará a páginas que no existen.

Quitarlo: pasa a borrador las tres páginas y desactiva el plugin. No guarda nada en WordPress.
