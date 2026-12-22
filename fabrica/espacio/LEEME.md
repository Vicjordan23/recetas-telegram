# Reel «del espacio a la tienda»

15 s en vertical: la Tierra vista desde el espacio, picado hasta España y un pueblo real, y la tienda de la marca en dibujo animado.

- `python crear.py <chollesla|recetas|voltio|brico>`: hace el reel del día. Solo genera voz, subtítulos y dibujo (menos de 1 min con 4 núcleos).
- `marcas.json`: nombre del letrero, colores, Telegram, web, voz, escaparate y guiones de cada marca (rotan por fecha).
- `clips/`: lo que ya está hecho y se reutiliza: el viaje realista por pueblo y la música.

Para añadir un pueblo: ponerlo en `pueblos.json` y ejecutar `descargar_pueblo.py`, `maqueta_datos.py` y `realista.py` (hace falta `npm i three playwright`
y, si three no está en esta carpeta, `THREE_DIR`). La música se rehace con `musica.py`.

Todo es gratuito y permite uso comercial. Hay que citar las fuentes (el vídeo ya las lleva en pequeño): NASA Blue Marble / GIBS (dominio público);
«Sentinel-2 cloudless» de EOX, con datos Copernicus Sentinel modificados 2016 (CC BY 4.0); PNOA y modelos del terreno, CC BY 4.0 scne.es;
Dirección General del Catastro. Letras Tilt Neon y Lilita One (licencia OFL). Música propia con el banco FluidR3 (MIT).
