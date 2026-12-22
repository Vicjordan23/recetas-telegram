# RAF Juntar

Lleva los análisis casi repetidos de recetasdeairfryer.com al análisis bueno del mismo modelo. Las páginas viejas siguen
guardadas en WordPress: al desactivar el plugin vuelven a verse.

- **Añadir una pareja:** línea en `rafj_mapa()`. Si la vieja tiene algo útil que la nueva no dice, se escribe un apartado
  en `mejoras/juntar/<nueva>.html` con `id="<vieja>"` y se pasa con el workflow «Mejoras en entradas publicadas», modo
  `juntar`, antes de subir el plugin.
- **Qué elegir:** el mismo modelo o casi, y que la vieja no tenga visitas (Jetpack, 90 días) ni clics que compensen
  (Search Console, 3 meses). Nunca un modelo del test (`raf-selector/catalogo.php`).
- **Publicar:** fusionar en GitHub no cambia la web. Hay que subir el ZIP de esta carpeta a WordPress, y desactivar y
  activar para vaciar la caché.
- **Deshacer:** desactivar el plugin y lanzar el workflow con modo `restaurar` y el número de la ejecución de `juntar`.

Tanda 1 (22/12/2026): 10 parejas. Comparar hacia el 19/1/2027 antes de hacer otra.
