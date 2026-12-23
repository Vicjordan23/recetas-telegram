# RAF Secciones

Plugin de recetasdeairfryer.com (23/12/2026). Hace tres cosas, sin modificar nada guardado:

- **Portada**: cada sección en su recuadro de color, con título grande e icono (`secciones.css`).
- **Menú lateral**: dentro de «Recetas», el grupo «Dietas e intolerancias» (vegetarianas, veganas, sin gluten, sin lactosa, sin huevo).
- **Páginas de dietas**: `[raf_dieta tipo="sin-gluten" lista="nuevas|todas|menu"]`. «nuevas» son las entradas con la etiqueta
  `dieta-<tipo>`; «todas», las recetas antiguas revisadas a mano de `listas.php`. La foto es siempre la imagen destacada, así que
  al cambiarla en WordPress cambia también aquí.

**Añadir una receta a una dieta**: ponle la etiqueta `dieta-sin-gluten` (o la que toque) en WordPress. No hay que tocar código.

**Deshacerlo**: desactivar el plugin. Vuelven la portada y el menú de antes; las páginas de dietas enseñarían el texto `[raf_dieta …]`,
así que habría que pasarlas a borrador.
