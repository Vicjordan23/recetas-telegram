# RAF Telegram

Plugin de WordPress para recetasdeairfryer.com (pedido de vic, 23/12/2026).

- Dos bloques con botón al canal en cada entrada: antes de los pasos (o de la segunda sección en guías y opiniones) y antes de la despedida.
- Tarjeta de salida, una vez por visita. Ordenador: el ratón sale por arriba tras 10 s. Móvil: se vuelve hacia arriba tras leer 25 s. No sale con el aviso de cookies abierto, si se llega desde Telegram ni a quien ya se unió.
- Desde la 1.2.0 ofrece recetas (el canal publica recetas y ofertas cada día, `publicar.yml`) y añade al final «Añádenos a tus favoritos de Google».
- Promete el PDF fijado en el canal (`bienvenida.py`). Si se quita el mensaje fijado, cambiar los textos.
- Clics: evento `telegram_join` de Google Analytics, solo con cookies aceptadas.
- La política de cookies añade su párrafo mientras el plugin esté activo.
- Para quitarlo: WordPress › Plugins › desactivar «RAF Telegram».
- 1.1.0 (23/12/2026): si la entrada lleva `<!--raft-aqui-->`, el bloque de arriba sale en ese punto.
