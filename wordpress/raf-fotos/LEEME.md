# RAF Fotos

Las normas de Amazon Afiliados (licencia, 2.h) no dejan guardar las fotos de producto de su API: solo su dirección, 24 horas
como mucho, y cada foto tiene que llevar a la ficha de ese producto (2.c.iii). La web tenía copias en sus subidas.

Al mostrar la página, sin tocar los artículos, cada foto de `datos.php` se cambia por:

- **La foto del día en Amazon**, con enlace a su ficha, dentro de los artículos y en los listados. Salen de
  `ofertas_recetas.json` (repo tesla-telegram, cada día a las 9:00). A las 24 horas dejan de usarse.
- **Una foto propia**, con el aviso «Imagen ilustrativa», en la cabecera del artículo, en lo que se comparte en redes, en los
  datos para Google y cuando Amazon no da foto o no se sabe seguro qué producto es.

En los listados, pulsar la foto de Amazon lleva a Amazon; el título y «Ver review» siguen llevando al análisis.

## Quitar los archivos guardados

Herramientas > RAF Fotos: «Quitar las copias de la web» cambia cada archivo por un dibujo con el mismo nombre y aparta los
originales en una carpeta cerrada. «Devolver los originales» lo deshace. «Borrar los originales apartados» es definitivo.

## Publicar y deshacer

- Fusionar en GitHub no cambia la web: hay que subir el ZIP de esta carpeta a WordPress y activarlo.
- Deshacer: si se quitaron los archivos, primero «Devolver los originales»; después, desactivar el plugin.

## Artículos nuevos

No subir fotos de Amazon a la biblioteca. Poner una foto propia con `data-raf-foto="ASIN"` en el `<img>`, como hace
`articulos_auto.py`: el plugin pone encima la del día.
