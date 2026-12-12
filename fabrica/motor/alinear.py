"""Alinea dos lecturas del mismo texto: lleva los tiempos conocidos de una (referencia) a la otra.

Método: coeficientes cepstrales cada 20 ms y alineación temporal dinámica (DTW), solo con numpy.
"""
import numpy as np

SR, SALTO, VENTANA, BANDAS, COEFS = 24000, 480, 960, 26, 13


def rasgos(m):
    x = np.asarray(m, dtype=np.float64) / 32768.0
    x = np.append(x[0], x[1:] - 0.97 * x[:-1])
    n = max(1, (len(x) - VENTANA) // SALTO + 1)
    idx = np.arange(VENTANA)[None, :] + SALTO * np.arange(n)[:, None]
    esp = np.abs(np.fft.rfft(x[idx] * np.hamming(VENTANA), 1024)) ** 2
    mel = np.linspace(2595 * np.log10(1 + 100 / 700.0), 2595 * np.log10(1 + 7600 / 700.0), BANDAS + 2)
    puntos = 700 * (10 ** (mel / 2595) - 1) * 1024 / SR
    k = np.arange(esp.shape[1])
    filtros = np.array([np.clip(np.minimum((k - a) / (b - a), (c - k) / (c - b)), 0, None)
                        for a, b, c in zip(puntos, puntos[1:], puntos[2:])])
    log = np.log(esp.dot(filtros.T) + 1e-7)
    dct = np.cos(np.pi * np.outer(np.arange(COEFS), np.arange(BANDAS) + 0.5) / BANDAS)
    c = log.dot(dct.T)
    c = (c - c.mean(axis=0)) / (c.std(axis=0) + 1e-6)
    return c.astype(np.float32)


def camino(a, b):
    """Para cada ventana de a, la ventana de b que le corresponde (media), y el coste medio del camino."""
    n, m = len(a), len(b)
    dist = np.sqrt(np.maximum(0, (a ** 2).sum(1)[:, None] + (b ** 2).sum(1)[None, :] - 2 * a.dot(b.T))).astype(np.float32)
    total = np.full((n + 1, m + 1), np.inf, dtype=np.float32)
    paso = np.zeros((n, m), dtype=np.int8)
    total[0, 0] = 0
    for d in range(n + m - 1):  # por diagonales: todas sus casillas son independientes
        i = np.arange(max(0, d - m + 1), min(n, d + 1))
        j = d - i
        op = np.stack([total[i, j], total[i, j + 1] + 0.15, total[i + 1, j] + 0.15])
        k = op.argmin(axis=0)
        total[i + 1, j + 1] = dist[i, j] + op[k, np.arange(len(i))]
        paso[i, j] = k
    i, j, suma, cuenta, coste = n - 1, m - 1, np.zeros(n), np.zeros(n), 0.0
    while True:
        suma[i] += j
        cuenta[i] += 1
        coste += dist[i, j]
        if i == 0 and j == 0:
            break
        k = paso[i, j]
        if i and (k != 2 or not j):
            i -= 1
            if k == 0 and j:
                j -= 1
        else:
            j -= 1
    return suma / np.maximum(1, cuenta), coste / cuenta.sum()


def mapa(ref, nuevo):
    """-> (función que convierte segundos de ref en segundos de nuevo, coste medio)"""
    c, coste = camino(rasgos(ref), rasgos(nuevo))
    centro = VENTANA / 2.0 / SR
    ta = np.arange(len(c)) * (SALTO / float(SR)) + centro
    tb = c * (SALTO / float(SR)) + centro
    return (lambda t: float(np.interp(t, ta, tb))), coste
