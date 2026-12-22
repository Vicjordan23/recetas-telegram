"""Tramo del espacio al pueblo: la Tierra real, con fotos de satélite y aéreas cada vez más cercanas.

Uso: python viaje.py <pueblo> <carpeta de fotogramas> [segundo ...]   (con segundos sueltos solo saca esas pruebas)
"""
import json
import math
import sys
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path

import cv2
import numpy as np

import camara as cam
from descargar_pueblo import AEREA, SATELITE, mercator

AQUI = Path(__file__).resolve().parent
ANCHO, ALTO = 1080, 1920
R = 6371000.0
MAR = np.float32([92, 52, 16])  # BGR
cv2.setNumThreads(1)


def leer(ruta):
    im = cv2.imread(str(ruta))
    if im is None:
        sys.exit("Falta %s: ejecuta descargar_pueblo.py" % ruta)
    return im


def paso(x, a, b):
    u = np.clip((x - a) / (b - a), 0, 1)
    return u * u * (3 - 2 * u)


def tono(im):
    """Mar de un azul parejo (los mosaicos traen franjas), tierra más clara."""
    f = im.astype(np.float32)
    b, g, r = f[..., 0], f[..., 1], f[..., 2]
    mar = paso(b - 1.12 * np.maximum(g, r), 0, 9) * paso(110 - g, 0, 40)
    mar = cv2.GaussianBlur(mar, (0, 0), 1.2)[..., None]
    f = 255 * (f / 255) ** 0.80
    return f * (1 - mar) + (0.18 * f + 0.82 * MAR) * mar


def saturar(im, k):
    gris = im @ np.float32([0.114, 0.587, 0.299])
    return np.clip(gris[..., None] + (im - gris[..., None]) * k + (k - 1) * np.float32([-22, 4, 26]), 0, 255)


class Capas:
    def __init__(self, nombre, p):
        g, d = AQUI / "datos" / "globo", AQUI / "datos" / nombre
        une = lambda k: np.vstack([np.hstack([leer(g / f"{k}-{j}{i}.jpg") for i in range(4)]) for j in range(2)])
        tierra, nubes = une("tierra"), une("nubes")
        dif = nubes.min(axis=2).astype(np.float32) - 0.75 * cv2.GaussianBlur(tierra, (0, 0), 3).min(axis=2)
        alfa = paso(dif, 62, 215)
        alfa[: 700] *= np.linspace(0, 1, 700, dtype=np.float32)[:, None]
        self.nubes = (alfa * 255).astype(np.uint8)
        t = tierra.astype(np.float32)
        agua = paso(34 - t.max(axis=2), 0, 14)[..., None]
        t = 255 * (t / 255) ** 0.82
        self.tierra = np.clip(t * (1 - agua) + MAR * agua, 0, 255).astype(np.uint8)
        self.x, self.y = mercator(p["lat"], p["lon"])
        self.capas = []
        previa = None
        for tipo, m in [("satelite", m) for m in SATELITE] + [("aerea", m) for m in AEREA]:
            crudo = leer(d / f"{tipo}-{m}.jpg")
            im = tono(crudo) if tipo == "satelite" or (m > 1000 and p.get("costa")) else crudo.astype(np.float32)
            if tipo == "aerea":
                im = saturar(im, p.get("saturacion", 1.0))
            valido = np.ones(im.shape[:2], np.float32)
            if tipo == "aerea":
                valido = 1 - cv2.dilate((crudo.min(axis=2) > 252).astype(np.uint8), np.ones((3, 3)))
                valido = cv2.morphologyEx(valido, cv2.MORPH_CLOSE, np.ones((9, 9))).astype(np.float32)
                valido = cv2.erode(valido, np.ones((41, 41)))
                valido = cv2.GaussianBlur(valido, (0, 0), 14)
            eje = np.abs(np.linspace(-1, 1, im.shape[1], dtype=np.float32))
            lejos = np.maximum(eje[None], eje[:, None])
            peso = paso(1 - lejos, 0.01, 0.24) * valido
            if tipo == "aerea" and m > 2500 and p.get("costa"):   # el mar se queda con el azul del satélite (la foto aérea lo trae a trozos)
                f = crudo.astype(np.float32)
                peso *= 1 - cv2.GaussianBlur(paso(f[..., 0] - 1.12 * f[..., 1:].max(axis=2), 0, 8), (0, 0), 3)
            # en el borde, cada foto toma el color de la más lejana; hacia el centro recupera el suyo
            base = self.ampliar(previa, m) if previa else self.trozo_globo(m, im.shape[0])
            s = 24
            chico = lambda q: cv2.GaussianBlur(cv2.resize(q, None, fx=1 / 8, fy=1 / 8, interpolation=cv2.INTER_AREA), (0, 0), s) + 4
            razon = np.clip(chico(base) / chico(im), 0.4, 2.2)
            razon = cv2.resize(razon, im.shape[1::-1], interpolation=cv2.INTER_LINEAR)
            centro = paso(1 - lejos, 0.25, 0.85)[..., None]
            im = np.clip(im * (razon * (1 - centro) + centro), 0, 255)
            im = base * (1 - peso[..., None]) + im * peso[..., None]
            previa = (im, m)
            pir = [np.clip(im, 0, 255).astype(np.uint8)]
            while pir[-1].shape[0] > 128:
                pir.append(cv2.resize(pir[-1], None, fx=0.5, fy=0.5, interpolation=cv2.INTER_AREA))
            borde = paso(1 - lejos, 0.0, 0.10)
            self.capas.append((m, pir, cv2.resize(borde, (256, 256), interpolation=cv2.INTER_AREA)))

    @staticmethod
    def ampliar(previa, m):
        im, m0 = previa
        n = im.shape[0]
        k = m / m0
        c = (n - 1) / 2
        M = np.float32([[k, 0, c - k * c], [0, k, c - k * c]])
        return cv2.warpAffine(im, M, (n, n), flags=cv2.INTER_LINEAR | cv2.WARP_INVERSE_MAP, borderMode=cv2.BORDER_REPLICATE)

    def trozo_globo(self, m, n):
        eje = np.linspace(-m, m, n)
        lon = np.degrees((self.x + eje) / 6378137.0)
        lat = np.degrees(2 * np.arctan(np.exp((self.y - eje) / 6378137.0)) - math.pi / 2)
        mx, my = np.meshgrid((lon + 180) / 360 * 8192 - 0.5, (90 - lat) / 180 * 4096 - 0.5)
        return cv2.remap(self.tierra, mx.astype(np.float32), my.astype(np.float32), cv2.INTER_LINEAR).astype(np.float32)


def ruido_nubes(n=1024, semilla=5):
    az = np.random.default_rng(semilla)
    f = np.fft.fftfreq(n)[:, None] ** 2 + np.fft.rfftfreq(n)[None] ** 2
    f[0, 0] = 1
    e = f ** (-0.92) * (f > (2.2 / n) ** 2)
    z = np.fft.irfft2(e * np.exp(2j * np.pi * az.random(e.shape)), s=(n, n))
    return ((z - z.min()) / (z.max() - z.min())).astype(np.float32)


def cielo(azar=11):
    """Estrellas y un velo de Vía Láctea."""
    az = np.random.default_rng(azar)
    im = np.zeros((ALTO, ANCHO, 3), np.float32)
    banda = ruido_nubes(2048, 9)[:ALTO, :ANCHO]
    yy, xx = np.mgrid[0:ALTO, 0:ANCHO].astype(np.float32)
    via = np.exp(-(((yy - 0.55 * xx - 250) / 330) ** 2)) * np.clip(banda * 2.2 - 0.7, 0, 1)
    im += via[..., None] * np.float32([46, 34, 34])
    for r, n, v in ((0.5, 5200, 330), (0.8, 900, 1500), (1.5, 90, 7000)):
        capa = np.zeros_like(im)
        x, y = az.integers(0, ANCHO, n), az.integers(0, ALTO, n)
        color = np.float32([255, 240, 225]) + az.normal(0, 25, (n, 3))
        capa[y, x] = color / 255 * (v * az.random((n, 1)) ** 2 + 25)
        im += cv2.GaussianBlur(capa, (0, 0), r) if r else capa
    return im


C = {}


def preparar(nombre):
    p = json.loads((AQUI / "pueblos.json").read_text(encoding="utf-8"))[nombre]
    C.update(p=p, capas=Capas(nombre, p), cielo=cielo(), nubes=ruido_nubes())
    f = ALTO / 2 / math.tan(math.radians(cam.CAMPO / 2))
    yy, xx = np.mgrid[0:ALTO, 0:ANCHO].astype(np.float32)
    C.update(f=f, u=(xx - (ANCHO - 1) / 2) / f, v=((ALTO - 1) / 2 - yy) / f)


def fotograma(t):
    p, c = C["p"], C["capas"]
    h = cam.altura(t)
    lat0, lon0 = (math.radians(q) for q in cam.centro(t, p))
    g = math.radians(cam.giro(t, p["rumbo"], p.get("ladeo", -24)))
    # rayo de cada píxel (cámara mirando al suelo), girado al rumbo: este, norte, abajo
    e = C["u"] * math.cos(g) + C["v"] * math.sin(g)
    n = -C["u"] * math.sin(g) + C["v"] * math.cos(g)
    q = 1 + C["u"] ** 2 + C["v"] ** 2
    D = R + h
    disc = D * D - q * (D * D - R * R)
    toca = disc > 0
    s = (D * D - R * R) / (D + np.sqrt(np.maximum(disc, 0)))   # distancia (vertical) hasta el suelo, estable de cerca
    E, N, U = e * s / R, n * s / R, (D - s) / R
    im = C["cielo"].copy() if h > 2e6 else np.zeros((ALTO, ANCHO, 3), np.float32)
    # a latitud y longitud
    sin_lat = np.clip(N * math.cos(lat0) + U * math.sin(lat0), -1, 1)
    lon = lon0 + np.arctan2(E, U * math.cos(lat0) - N * math.sin(lat0))
    suelo = np.zeros_like(im)
    escala = h / C["f"]  # metros por píxel en el centro
    if h > 4e5:
        lat = np.arcsin(sin_lat)
        mx = ((np.degrees(lon) + 180) % 360) / 360 * 8192 - 0.5
        my = (90 - np.degrees(lat)) / 180 * 4096 - 0.5
        mx, my = mx.astype(np.float32), my.astype(np.float32)
        tex = c.tierra if escala < 7000 else c.tierra_media
        k = tex.shape[1] / 8192
        suelo = cv2.remap(tex, mx * k, my * k, cv2.INTER_LINEAR, borderMode=cv2.BORDER_WRAP).astype(np.float32)
    if h < 1.5e7:
        X = (lon * 6378137.0 - c.x)
        Y = np.arctanh(np.clip(sin_lat, -0.9999, 0.9999)) * 6378137.0 - c.y
        vista = max(np.abs(X[ALTO // 2]).max(), np.abs(Y[:, ANCHO // 2]).max())
        for m, pir, borde in c.capas:
            if m > 14 * vista or m < vista * 0.04:
                continue
            nivel = int(np.clip(round(math.log2(max(1, escala / (2 * m / 2048) / math.cos(lat0))) - 0.3), 0, len(pir) - 1))
            tex = pir[nivel]
            z = tex.shape[0]
            a, b = ((X / m + 1) / 2 * z - 0.5).astype(np.float32), ((1 - Y / m) / 2 * z - 0.5).astype(np.float32)
            capa = cv2.remap(tex, a, b, cv2.INTER_CUBIC if nivel == 0 else cv2.INTER_LINEAR, borderMode=cv2.BORDER_REPLICATE).astype(np.float32)
            k = 256 / z
            w = cv2.remap(borde, a * k, b * k, cv2.INTER_LINEAR, borderMode=cv2.BORDER_CONSTANT)
            w *= float(paso(m / vista, 0.05, 0.18)) * (1 if m < 2e6 else float(paso(1.5e7 - h, 0, 6e6)))
            suelo += (capa - suelo) * w[..., None]
    # sol arriba a la izquierda, nubes reales con su sombra, brillo del mar y atmósfera
    if h > 2.5e5:
        k = float(paso(math.log(h), math.log(2.5e5), math.log(5e6)))
        sol = np.float32([-0.52, 0.42, 0.74])
        a, b = C["u"] * s / R, C["v"] * s / R
        luz = a * sol[0] + b * sol[1] + U * sol[2]
        dia = paso(luz, -0.10, 0.55)
        alfa = 0
        if h > 4e5:
            alfa = cv2.remap(c.nubes, mx, my, cv2.INTER_LINEAR, borderMode=cv2.BORDER_WRAP).astype(np.float32) / 255
            som = cv2.remap(c.nubes, mx - 5, my - 4, cv2.INTER_LINEAR, borderMode=cv2.BORDER_WRAP).astype(np.float32) / 255
            kn = float(paso(math.log(h), math.log(6e5), math.log(3.5e6)))
            suelo *= (1 - 0.45 * kn * som)[..., None]
        azul = paso(suelo[..., 0] - suelo[..., 2], 30, 70)
        cosv = np.clip((U * D / R - 1) / (np.sqrt(np.maximum(1e-9, a * a + b * b + (D / R - U) ** 2))), 0, 1)
        vista_v = np.stack([-a, -b, D / R - U], -1)
        medio = vista_v / np.linalg.norm(vista_v, axis=-1, keepdims=True) + sol
        medio /= np.linalg.norm(medio, axis=-1, keepdims=True)
        brillo = np.clip(medio[..., 0] * a + medio[..., 1] * b + medio[..., 2] * U, 0, 1)
        suelo += ((90 * brillo ** 60 + 60 * brillo ** 14) * azul * k)[..., None] * np.float32([0.9, 0.97, 1.0])
        if h > 4e5:
            suelo += ((205 + 45 * alfa)[..., None] - suelo) * (alfa * 0.95 * kn)[..., None]
        suelo *= (1 - k + k * (0.03 + 0.99 * dia))[..., None]
        borde = (1 - cosv) ** 3.2
        suelo += (np.float32([255, 176, 92]) * (0.10 + 0.95 * borde[..., None]) * (dia * k)[..., None])
        # halo fuera del disco
        roce = D / np.sqrt(q) * np.sqrt(np.maximum(q - 1, 0)) / R - 1   # altura mínima del rayo sobre el suelo, en radios
        w = np.sqrt(np.maximum(1e-9, q - 1))
        lado = paso((C["u"] * sol[0] + C["v"] * sol[1]) / w, -0.75, 0.7) * 0.95 + 0.05
        halo = np.exp(-np.maximum(roce, 0) / 0.011) * 1.0 + 0.22 * np.exp(-np.maximum(roce, 0) / 0.05)
        im += (halo * lado * k)[..., None] * np.float32([255, 170, 80])
        ancho = D / C["f"] / R * 1.2
        mezcla = np.clip(0.5 - roce / ancho, 0, 1) * toca
        im = im * (1 - mezcla[..., None]) + suelo * mezcla[..., None]
    else:
        im = suelo
    # se atraviesan nubes de verdad: varios planos de vapor a distinta altura
    if h < 60000:
        pr = float(paso(60000 - h, 0, 30000))
        for z, lado, dens, sx in ((9000, 26000, 0.60, 0.13), (6500, 17000, 0.585, 0.55), (4200, 11000, 0.575, 0.81), (2700, 7000, 0.575, 0.37)):
            d = h - z
            if d < 25:
                continue
            a = ((e * d / lado + sx) * 1024).astype(np.float32)
            b = ((n * d / lado + 1.7 * sx) * 1024).astype(np.float32)
            den = cv2.remap(C["nubes"], a, b, cv2.INTER_LINEAR, borderMode=cv2.BORDER_WRAP)
            den2 = cv2.remap(C["nubes"], a * 4.1, b * 4.1, cv2.INTER_LINEAR, borderMode=cv2.BORDER_WRAP)
            den = den + 0.16 * (den2 - 0.5)
            al = paso(den, dens, dens + 0.20) * pr * float(paso(d, 25, 900)) * 0.95
            sombra = 232 + 23 * paso(den, dens + 0.05, dens + 0.3)
            im += (sombra[..., None] * np.float32([1.0, 0.985, 0.97]) - im) * al[..., None]
    return np.clip(im, 0, 255).astype(np.uint8)


def estela(im, t):
    """Desenfoque de movimiento: la imagen, vista un poco más cerca y girada, a lo largo del obturador."""
    z = cam.altura(t) / cam.altura(t + 0.4 / cam.FPS)
    a = -(cam.giro(t + 0.4 / cam.FPS, 0, C["p"].get("ladeo", -24)) - cam.giro(t, 0, C["p"].get("ladeo", -24)))
    if z < 1.01:
        return im
    n = 14
    ac = np.zeros(im.shape, np.uint16)
    for i in range(n):
        u = i / (n - 1)
        M = cv2.getRotationMatrix2D(((ANCHO - 1) / 2, (ALTO - 1) / 2), a * u, z ** u)
        ac += cv2.warpAffine(im, M, (ANCHO, ALTO), flags=cv2.INTER_LINEAR, borderMode=cv2.BORDER_REPLICATE)
    return (ac // n).astype(np.uint8)


def acabado(im, t):
    """Contraste de cine, igual en los dos tramos reales."""
    lut = C.setdefault("lut", np.clip(255 * (lambda x: x + 0.045 * np.sin((x - 0.5) * 2 * np.pi) * 0.9 * (x > 0) * np.minimum(1, x * 4))(np.arange(256) / 255), 0, 255).astype(np.uint8))
    return cv2.LUT(im, lut)


def tarea(a):
    i, destino = a
    t = i / cam.FPS
    cv2.imwrite(str(destino / ("%04d.jpg" % i)), acabado(estela(fotograma(t), t), t), [cv2.IMWRITE_JPEG_QUALITY, 96])


def main():
    nombre, destino = sys.argv[1], Path(sys.argv[2])
    destino.mkdir(parents=True, exist_ok=True)
    preparar(nombre)
    c = C["capas"]
    c.tierra_media = cv2.resize(c.tierra, (4096, 2048), interpolation=cv2.INTER_AREA)
    cuales = [round(float(s) * cam.FPS) for s in sys.argv[3:]] or range(math.ceil(cam.T_MAQUETA * cam.FPS) + 6)
    with ProcessPoolExecutor(4) as ex:   # los hijos heredan las fotos ya cargadas
        list(ex.map(tarea, [(i, destino) for i in cuales]))


if __name__ == "__main__":
    main()
