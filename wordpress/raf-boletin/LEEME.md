# RAF Boletín
Alta al menú semanal por correo con la newsletter de Jetpack (doble confirmación y baja incluidas, sin claves nuevas).
- El correo lo prepara `boletin.py` (flujo «Boletín semanal»): los viernes deja una entrada programada en la categoría «Boletín» para el sábado a las 9:00. Al publicarse, Jetpack la manda.
- Interruptor: la página `/menu-semanal-por-correo/` (`pagina.html`). En borrador no hay formularios y no se prepara ningún envío.
- Los correos no llevan enlaces de Amazon: Afiliados no los permite en correos. `boletin.py` se para si aparece alguno.
- Quitarlo: primero la página a borrador, después desactivar el plugin.
