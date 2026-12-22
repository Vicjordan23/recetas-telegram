"""Hace el tramo realista completo (del espacio a la fachada) y lo guarda como clips/<pueblo>.mp4.

Solo se ejecuta una vez por pueblo: después, cada reel diario reutiliza el clip.   Uso: python realista.py <pueblo> [carpeta]
"""
import json
import math
import subprocess
import sys
import tempfile
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path

import cv2
import numpy as np

import camara as cam
import viaje

AQUI = Path(__file__).resolve().parent
FUNDIDO = 6


def main():
    nombre = sys.argv[1]
    tmp = Path(sys.argv[2] if len(sys.argv) > 2 else tempfile.mkdtemp())
    a, b = tmp / "globo", tmp / "maqueta"
    for d in (a, b):
        d.mkdir(parents=True, exist_ok=True)
    viaje.preparar(nombre)
    c = viaje.C["capas"]
    c.tierra_media = cv2.resize(c.tierra, (4096, 2048), interpolation=cv2.INTER_AREA)
    corte, fin = math.ceil(cam.T_MAQUETA * cam.FPS), math.ceil(cam.T_FIN * cam.FPS)
    with ProcessPoolExecutor(4) as ex:
        list(ex.map(viaje.tarea, [(i, a) for i in range(corte + FUNDIDO)]))
    p, poses = viaje.C["p"], []
    for i in range(corte, fin + 1):
        t, n = i / cam.FPS, 14 if i / cam.FPS < 6.1 else 8
        poses.append({"i": i, "poses": [[*cam.maqueta(t + 0.4 / cam.FPS * k / n, p), t + 0.4 / cam.FPS * k / n] for k in range(n)]})
    (tmp / "poses.json").write_text(json.dumps(poses))
    procs = [subprocess.Popen(["node", str(AQUI / "maqueta.js"), nombre, str(tmp / "poses.json"), str(b), str(k), "3"]) for k in range(3)]
    if any(q.wait() for q in procs):
        sys.exit("La maqueta ha fallado")
    (AQUI / "clips").mkdir(exist_ok=True)
    salida = AQUI / "clips" / (nombre + ".mp4")
    ff = subprocess.Popen(["ffmpeg", "-y", "-v", "error", "-f", "rawvideo", "-pix_fmt", "bgr24", "-s", "1080x1920", "-r", str(cam.FPS), "-i", "-",
                           "-c:v", "libx264", "-preset", "slow", "-crf", "16", "-pix_fmt", "yuv420p", "-colorspace", "bt709", "-color_primaries", "bt709",
                           "-color_trc", "bt709", "-vf", "scale=out_color_matrix=bt709", str(salida)], stdin=subprocess.PIPE)
    for i in range(fin + 1):
        im = cv2.imread(str((a if i < corte else b) / ("%04d.jpg" % i)))
        if i >= corte:
            im = viaje.acabado(im, 0)
            if i < corte + FUNDIDO:
                k = (i - corte + 1) / (FUNDIDO + 1)
                im = cv2.addWeighted(im, k, cv2.imread(str(a / ("%04d.jpg" % i))), 1 - k, 0)
        ff.stdin.write(np.ascontiguousarray(im).tobytes())
    ff.stdin.close()
    if ff.wait():
        sys.exit("ffmpeg ha fallado")
    print("listo:", salida, round(salida.stat().st_size / 1e6, 1), "MB")


if __name__ == "__main__":
    main()
