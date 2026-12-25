#!/usr/bin/env python3
"""Genera con IA las fotos de las recetas de recetas.py (portada y una por paso). Gratis: FLUX.2-klein-4B (Apache 2.0) en CPU.

Lo lanza el workflow «Fotos de recetas nuevas con IA», que reparte las recetas entre varias máquinas.
Uso: python3 fotos.py MOTOR MODELOS SALIDA PARTE PARTES [nombre[:semilla] ...]
  Con nombres solo hace esas fotos; así se repiten las que salgan mal con otra semilla.
"""
import subprocess
import sys
import time
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))  # guias.py usa la etiqueta de articulos_auto.py
from guias import GUIAS  # noqa: E402
from recetas import RECETAS  # noqa: E402

ESTILO = (" Realistic food photograph, 50mm lens, soft natural window light, shallow depth of field, home kitchen, warm tones, "
          "appetizing texture, no text, no people's faces.")
CESTA = "a modern black air fryer drawer basket with a perforated bottom"


def nombre(slug):
    return slug.replace("-en-freidora-de-aire", "")


def portada(r):
    """Nombre de la foto de portada: el aparato de la sección nueva ya va en la dirección de la receta."""
    return nombre(r["slug"]) + ("-receta" if r.get("aparato") else "-freidora-de-aire")


def fotos():
    """{nombre: (indicaciones, ancho, alto)}: portada «<receta>-freidora-de-aire» y «<receta>-paso-N»."""
    todas = {}
    for r in RECETAS:
        n = nombre(r["slug"])
        todas[portada(r)] = (r["foto"] + ESTILO, 1024, 688)
        for i, paso in enumerate(r["pasos"], 1):
            todas[f"{n}-paso-{i}"] = (paso[3].replace("{F}", CESTA) + ESTILO, 640, 432)
    for g in GUIAS:
        todas[f"{g['slug']}-guia"] = (g["foto"] + ESTILO, 1024, 688)
    # las portadas tardan más: van primero para que se repartan por igual entre las máquinas
    return dict(sorted(todas.items(), key=lambda f: -f[1][1]))


def main():
    from PIL import Image  # solo hace falta al generar: publicar.py usa este módulo sin Pillow

    motor, modelos, salida, parte, partes = sys.argv[1], Path(sys.argv[2]), Path(sys.argv[3]), int(sys.argv[4]), int(sys.argv[5])
    todas = fotos()
    pedidas = [p.partition(":") for p in sys.argv[6:]] or [(n, "", "") for n in todas]
    salida.mkdir(parents=True, exist_ok=True)
    fallos = 0
    for n, _, semilla in pedidas[parte::partes]:
        texto, ancho, alto = todas[n]
        png, inicio = salida / f"{n}.png", time.time()
        r = subprocess.run([motor, "--diffusion-model", modelos / "klein.gguf", "--vae", modelos / "vae.safetensors",
                            "--llm", modelos / "qwen.gguf", "-p", texto, "--cfg-scale", "1.0", "--steps", "4",
                            "--sampling-method", "euler", "--diffusion-fa", "-W", str(ancho), "-H", str(alto),
                            "-s", semilla or "7", "-t", "4", "-o", png], capture_output=True, text=True)
        print(n, r.returncode, round(time.time() - inicio), "s", flush=True)
        if r.returncode or not png.exists():
            fallos += 1
            print((r.stdout + r.stderr)[-1500:])
            continue
        Image.open(png).convert("RGB").save(png.with_suffix(".jpg"), quality=88, progressive=True)
        png.unlink()
    sys.exit(1 if fallos else 0)


if __name__ == "__main__":
    main()
