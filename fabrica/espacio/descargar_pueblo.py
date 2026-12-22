"""Descarga (una sola vez por pueblo) las imágenes y datos abiertos con los que se hace el viaje desde el espacio.

Uso: python descargar_pueblo.py <pueblo>      (los pueblos están en pueblos.json)

Fuentes, todas gratuitas y con uso comercial permitido:
  NASA Blue Marble y nubes VIIRS (GIBS)       dominio público
  Sentinel-2 cloudless 2016 (EOX)             CC BY 4.0
  Ortofoto PNOA y modelos del terreno (IGN)   CC BY 4.0 (scne.es)
  Edificios del Catastro (INSPIRE)            uso libre citando la fuente
"""
import json
import math
import sys
import time
import urllib.parse
import urllib.request
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

from pyproj import Transformer

AQUI = Path(__file__).resolve().parent
R = 6378137.0
GIBS = "https://gibs.earthdata.nasa.gov/wms/epsg4326/best/wms.cgi"
EOX = "https://tiles.maps.eox.at/wms"
PNOA = "https://www.ign.es/wms-inspire/pnoa-ma"
MDT = "https://servicios.idee.es/wcs-inspire/mdt"
MDS = "https://wcs-mds.idee.es/mds"
CATASTRO = "http://ovc.catastro.meh.es/INSPIRE/wfsBU.aspx"
# medio lado (metros Mercator) de cada foto cuadrada, de lejos a cerca
SATELITE = [3_000_000, 1_200_000, 480_000, 190_000, 76_000, 30_000, 12_000]
AEREA = [12_000, 4_500, 2_000, 800]


def mercator(lat, lon):
    return R * math.radians(lon), R * math.log(math.tan(math.pi / 4 + math.radians(lat) / 2))


def bajar(url, parametros, destino, minimo=2000):
    if destino.exists():
        return
    completa = url + "?" + urllib.parse.urlencode(parametros, safe=":,()/")
    for intento in range(4):
        try:
            pet = urllib.request.Request(completa, headers={"User-Agent": "Mozilla/5.0 (X11; Linux x86_64)"})
            datos = urllib.request.urlopen(pet, timeout=120).read()
            if len(datos) < minimo or b"ExceptionReport" in datos[:600]:
                raise OSError("respuesta rara: %r" % datos[:200])
            destino.write_bytes(datos)
            return print("  ", destino.name, len(datos) // 1024, "KB", flush=True)
        except OSError as e:
            error = e
            time.sleep(2 ** intento * 2)
    sys.exit("No se ha podido bajar %s: %s" % (destino.name, error))


def wms(capa, srs, caja, ancho, alto, **mas):
    return {"SERVICE": "WMS", "VERSION": "1.1.1", "REQUEST": "GetMap", "LAYERS": capa, "STYLES": "", "SRS": srs,
            "BBOX": ",".join("%.6f" % v for v in caja), "WIDTH": ancho, "HEIGHT": alto, "FORMAT": "image/jpeg", **mas}


def main():
    nombre = sys.argv[1]
    p = json.loads((AQUI / "pueblos.json").read_text(encoding="utf-8"))[nombre]
    globo, d = AQUI / "datos" / "globo", AQUI / "datos" / nombre
    globo.mkdir(parents=True, exist_ok=True)
    d.mkdir(parents=True, exist_ok=True)
    tareas = []
    for i in range(4):
        for j in range(2):
            caja = (-180 + 90 * i, 90 - 90 * (j + 1), -90 + 90 * i, 90 - 90 * j)
            tareas.append((GIBS, wms("BlueMarble_NextGeneration", "EPSG:4326", caja, 2048, 2048), globo / f"tierra-{j}{i}.jpg"))
            tareas.append((GIBS, wms("VIIRS_SNPP_CorrectedReflectance_TrueColor", "EPSG:4326", caja, 2048, 2048, TIME=p.get("dia_nubes", "2024-06-21")),
                           globo / f"nubes-{j}{i}.jpg"))
    x, y = mercator(p["lat"], p["lon"])
    for m in SATELITE:
        tareas.append((EOX, wms("s2cloudless_3857", "EPSG:3857", (x - m, y - m, x + m, y + m), 2048, 2048), d / f"satelite-{m}.jpg"))
    for m in AEREA:
        tareas.append((PNOA, wms("OI.OrthoimageCoverage", "EPSG:3857", (x - m, y - m, x + m, y + m), 2048, 2048), d / f"aerea-{m}.jpg"))
    # maqueta 3D: todo en UTM, centrado en el punto de llegada
    e, n, utm = p["utm"][0], p["utm"][1], "EPSG:%d" % p["utm"][2]
    for m in (1600, 400):
        tareas.append((PNOA, wms("OI.OrthoimageCoverage", utm, (e - m, n - m, e + m, n + m), 4096, 4096), d / f"suelo-{m}.jpg"))
    tareas.append((CATASTRO, {"service": "WFS", "version": "2.0.0", "request": "GetFeature", "typenames": "BU.BUILDINGPART",
                              "srsname": "EPSG::%d" % p["utm"][2], "bbox": "%d,%d,%d,%d" % (e - 420, n - 420, e + 420, n + 420)}, d / "edificios.gml"))
    # alturas del terreno, de los edificios y de los árboles (rejillas en UTM 30)
    a, b = Transformer.from_crs(utm, "EPSG:25830", always_xy=True).transform(e, n)
    caja = [round(v) for v in (a - 1300, a + 1300, b - 1300, b + 1300)]
    (d / "alturas.json").write_text(json.dumps(caja))
    for url, capa, fichero in ((MDT, "Elevacion25830_5", "terreno"), (MDS, "mdsn_e025", "casas"), (MDS, "mdsn_v025", "arboles")):
        tareas.append((url, [("SERVICE", "WCS"), ("VERSION", "2.0.1"), ("REQUEST", "GetCoverage"), ("COVERAGEID", capa),
                             ("SUBSET", "x(%d,%d)" % tuple(caja[:2])), ("SUBSET", "y(%d,%d)" % tuple(caja[2:])), ("FORMAT", "image/tiff")], d / (fichero + ".tif")))
    with ThreadPoolExecutor(6) as ex:
        list(ex.map(lambda t: bajar(*t), tareas))


if __name__ == "__main__":
    main()
