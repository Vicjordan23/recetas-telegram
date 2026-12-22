# Reel «del espacio a la tienda»

15 s en vertical: la Tierra vista desde el espacio, picado hasta España, el centro de Madrid (modelo 3D con datos reales) y la tienda de la marca en dibujo animado.
Cada día sale uno en cada web, en lugar del primer reel de producto (el total diario no cambia).

- `python crear.py <chollesla|recetas|voltio|brico> [--fecha AAAA-MM-DD] [--escena '{"gag": "oso"}']`: hace el reel de ese día. Solo genera voz, subtítulos y dibujo.
- `guiones.py`: qué cambia cada día según la fecha y la marca: plaza, luz (día, tarde, noche, lluvia, nieve, adornos de Navidad), sorpresa en la calle,
  gente, música y textos. `python guiones.py` enseña lo que toca los próximos 14 días. En un año no se repite ninguna combinación.
- `marcas.json`: letrero, colores, Telegram, web, voz, escaparate y banco de frases de cada marca (`viajes`, `tiendas`, `cierres`). Para añadir frases basta con
  escribirlas ahí; el viaje tiene que caber en 6 s y tienda + cierre en 8 s.
- `dibujo.js`: la tienda, la calle, los personajes (`quien`) y las sorpresas (`GAGS`).
- `diario.py` y `diario.sh`: lo que llaman los flujos `publicar.yml` de los 4 repositorios. Los otros tres descargan esta carpeta cada día, así que
  un cambio aquí vale para todas las webs. Si algo falla, ese día salen los reels de producto de siempre.
- `clips/`: lo que ya está hecho y se reutiliza: el viaje realista a cada plaza y las tres músicas.

Para añadir un sitio: ponerlo en `pueblos.json`, ejecutar `descargar_pueblo.py`, `maqueta_datos.py` y `realista.py` (hace falta `npm i three playwright`
y, si three no está en esta carpeta, `THREE_DIR`) y añadirlo a `LUGARES` en `guiones.py`. La música se rehace con `musica.py`.
Para probar sin publicar: flujo «Probar reel del espacio».

Todo es gratuito y permite uso comercial. Hay que citar las fuentes (el vídeo ya las lleva en pequeño): NASA Blue Marble / GIBS (dominio público);
«Sentinel-2 cloudless» de EOX, con datos Copernicus Sentinel modificados 2016 (CC BY 4.0); PNOA y modelos del terreno, CC BY 4.0 scne.es;
Dirección General del Catastro. Letras Tilt Neon y Lilita One (licencia OFL). Música propia con el banco FluidR3 (MIT). Los personajes son inventados.
