"""Prepara la maqueta 3D del pueblo (terreno, casas y árboles reales) para maqueta.html.  Uso: python maqueta_datos.py <pueblo>"""
import json
import re
import sys
from pathlib import Path

import cv2
import numpy as np
from pyproj import Transformer

AQUI = Path(__file__).resolve().parent


def main():
    nombre = sys.argv[1]
    d = AQUI / "datos" / nombre
    p = json.loads((AQUI / "pueblos.json").read_text(encoding="utf-8"))[nombre]
    e0, n0, epsg = p["utm"]
    x0, x1, y0, y1 = json.loads((d / "alturas.json").read_text())
    a30 = Transformer.from_crs("EPSG:%d" % epsg, "EPSG:25830", always_xy=True)
    capas = {k: np.maximum(cv2.imread(str(d / (k + ".tif")), cv2.IMREAD_UNCHANGED).astype(np.float32), 0) for k in ("terreno", "casas", "arboles")}

    def mira(capa, x, y, inter=cv2.INTER_LINEAR):
        """Valor de una rejilla en puntos locales."""
        im = capas[capa]
        a, b = a30.transform(np.asarray(x, float) + e0, np.asarray(y, float) + n0)
        mx = (a - x0) / (x1 - x0) * im.shape[1] - 0.5
        my = (y1 - b) / (y1 - y0) * im.shape[0] - 0.5
        return cv2.remap(im, np.atleast_2d(mx).astype(np.float32), np.atleast_2d(my).astype(np.float32), inter, borderMode=cv2.BORDER_REPLICATE)

    capas["terreno"] = cv2.GaussianBlur(capas["terreno"], (0, 0), 1.2)
    n, medio = 241, 1200
    eje = np.linspace(-medio, medio, n)
    gx, gy = np.meshgrid(eje, eje)
    cero = 0.0 if p.get("costa") else float(mira("terreno", [0], [0])[0, 0])   # tierra adentro, la cota 0 es la de la plaza
    terreno = mira("terreno", gx, gy) - cero

    gml = (d / "edificios.gml").read_text(encoding="utf-8", errors="replace")
    casas, mascara = [], np.zeros((1700, 1700), np.uint8)
    for parte in re.split(r"<[\w-]+:BuildingPart ", gml)[1:]:
        m = re.search(r"posList[^>]*>([^<]+)<", parte)
        plantas = re.search(r"numberOfFloorsAboveGround>(\d+)<", parte)
        if not m or not plantas or int(plantas.group(1)) == 0:
            continue
        v = np.array(m.group(1).split(), float).reshape(-1, 2) - (e0, n0)
        if np.allclose(v[0], v[-1]):
            v = v[:-1]
        if len(v) < 3:
            continue
        area = 0.5 * float(np.sum(v[:, 0] * np.roll(v[:, 1], -1) - np.roll(v[:, 0], -1) * v[:, 1]))
        if abs(area) < 14 or np.abs(v).max() > 640:
            continue
        if area < 0:
            v = v[::-1]
        c = v.mean(axis=0)
        dentro = c + (v - c) * 0.6
        medido = float(np.median(mira("casas", dentro[:, 0], dentro[:, 1])))
        alto = medido if 2.6 < medido < 60 else int(plantas.group(1)) * 3.0
        suelo = mira("terreno", v[:, 0], v[:, 1])[0] - cero
        casas.append({"v": [[round(float(a), 2), round(float(b), 2)] for a, b in v], "h": round(max(3.0, alto), 1),
                      "s": round(float(suelo.min()), 1), "t": round(float(np.median(suelo)), 1)})
        cv2.fillPoly(mascara, [np.round((v + 850)).astype(np.int32)], 255)

    mascara = cv2.dilate(mascara, np.ones((7, 7)))
    # árboles: máximos locales de la vegetación medida por láser, fuera de las casas
    eje = np.arange(-420, 420, 2.5)
    ax, ay = np.meshgrid(eje, eje)
    alto = mira("arboles", ax, ay, cv2.INTER_NEAREST)
    pico = (alto == cv2.dilate(alto, np.ones((5, 5)))) & (alto > 3.4) & (alto < 16)
    az = np.random.default_rng(3)
    arboles = []
    for x, y, h in zip(ax[pico], ay[pico], alto[pico]):
        if mascara[int(y + 850), int(x + 850)] or (p.get("costa") and float(mira("terreno", [x], [y])[0, 0]) < 0.3):
            continue
        arboles.append([round(float(x + az.uniform(-1, 1)), 1), round(float(y + az.uniform(-1, 1)), 1),
                        round(float(mira("terreno", [x], [y])[0, 0]) - cero, 1), round(float(h), 1)])
    # mar: azul oscuro en la foto y cota cero
    for m in (400, 1600):
        s = cv2.resize(cv2.imread(str(d / f"suelo-{m}.jpg")), (1024, 1024), interpolation=cv2.INTER_AREA).astype(np.float32)
        eje = (np.arange(1024) + 0.5) / 1024 * 2 * m - m
        cota = mira("terreno", *np.meshgrid(eje, -eje))
        mar = ((s[..., 0] > s[..., 2] + 4) & (s.max(axis=2) < 150) & (cota < 1.0)) | ((s.min(axis=2) > 252) & (cota < 1.0))
        mar = cv2.morphologyEx(mar.astype(np.uint8), cv2.MORPH_CLOSE, np.ones((9, 9)))
        num, et, st, _ = cv2.connectedComponentsWithStats(mar)
        for i in range(1, num):
            if st[i, 4] < 6000:
                mar[et == i] = 0
        tapa = 1 - mar
        num, et, st, _ = cv2.connectedComponentsWithStats(tapa)
        for i in range(1, num):  # barcos: también son mar
            if st[i, 4] < 1500:
                mar[et == i] = 1
        cv2.imwrite(str(d / f"mar-{m}.png"), cv2.GaussianBlur(mar * 255, (0, 0), 1.2))
    (d / "maqueta.json").write_text(json.dumps({"n": n, "medio": medio, "terreno": [round(float(z), 1) for z in terreno.ravel()],
                                                "casas": casas, "arboles": arboles, "pueblo": p}), encoding="utf-8")
    print(len(casas), "casas,", len(arboles), "árboles")


if __name__ == "__main__":
    main()
