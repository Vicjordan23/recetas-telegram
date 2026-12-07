#!/bin/bash
# Copia Proyectos/whatsapp-mensajes.txt a mensajes.txt y lo sube al repo recetas-telegram.
# Se ejecuta tras añadir un mensaje nuevo a whatsapp-mensajes.txt (paso final de cada pieza nueva).
set -e
cd "$(dirname "$0")"
cp ../whatsapp-mensajes.txt mensajes.txt
if git diff --quiet -- mensajes.txt; then
  echo "mensajes.txt ya estaba al dia"
  exit 0
fi
git add mensajes.txt
git -c user.name="Vicjordan23" -c user.email="victor.martin.juanas@gmail.com" commit -q -m "Mensajes actualizados

Co-Authored-By: Claude Sonnet 5.5 <noreply@anthropic.com>"
git pull -q --rebase   # el robot de los vídeos guarda su estado en el repo (07/12)
git push -q
echo "mensajes.txt subido: $(python -c 'from mensajes import cargar; print(len(cargar()))') mensajes con enlace"
