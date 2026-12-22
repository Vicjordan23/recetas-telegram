"""Recorrido de la cámara: del espacio a la puerta de la tienda. Lo comparten el globo (viaje.py) y la maqueta (maqueta.html).

Coordenadas locales en metros (x este, y norte, z altura) con el origen en el punto de llegada del pueblo."""
import math

FPS = 30
T_MAQUETA = 4.9  # a partir de aquí se ve la maqueta 3D
T_FIN = 6.9      # llega a la fachada
CAMPO = 50.0      # campo de visión vertical (grados)


def suave(u):
    u = min(1.0, max(0.0, u))
    return u * u * (3 - 2 * u)


# (segundo, altura en metros): globo, caída, un respiro para reconocer España y picado hasta el pueblo
CLAVES = [(0.0, 1.95e7), (0.6, 1.80e7), (1.75, 3.6e6), (2.45, 1.75e6), (T_MAQUETA, 900.0), (T_MAQUETA + 0.6, 170.0)]
ESPANA = (39.9, -3.4)     # lo que queda en el centro al pasar por España, si el sitio no dice otra cosa


def _pendientes():
    x, y = [c[0] for c in CLAVES], [math.log(c[1]) for c in CLAVES]
    d = [(b - a) / (q - p) for p, q, a, b in zip(x, x[1:], y, y[1:])]
    m = [d[0]] + [2 * a * b / (a + b) if a * b > 0 else 0 for a, b in zip(d, d[1:])] + [d[-1]]
    return x, y, m


_X, _Y, _M = _pendientes()


def altura(t):
    """Altura sobre el suelo mientras se cae en vertical (interpolación suave del logaritmo: se percibe como zoom continuo)."""
    t = min(max(t, _X[0]), _X[-1])
    k = max(i for i in range(len(_X) - 1) if _X[i] <= t)
    h = _X[k + 1] - _X[k]
    u = (t - _X[k]) / h
    y = (_Y[k] * (1 + 2 * u) * (1 - u) ** 2 + h * _M[k] * u * (1 - u) ** 2
         + _Y[k + 1] * u * u * (3 - 2 * u) + h * _M[k + 1] * u * u * (u - 1))
    return math.exp(y)


def giro(t, rumbo, ladeo=-24):
    """Rumbo (grados) de lo que queda arriba en la imagen: España se ve con el norte arriba y se acaba mirando a la fachada."""
    return ladeo * (1 - suave(t / 1.9)) + rumbo * suave((t - 2.3) / (T_MAQUETA - 2.3))


def centro(t, p):
    """Punto de la Tierra que queda en el centro: gira desde donde diga p["salida"] (el Atlántico), pasa por España y termina en el pueblo."""
    f = 1 - suave(t / 1.9)
    g = suave((math.log(altura(t)) - math.log(2.5e5)) / (math.log(2.2e6) - math.log(2.5e5)))
    lat, lon, esp = p["lat"], p["lon"], p.get("espana", ESPANA)
    dlat, dlon = p.get("salida", (-20, -58))
    return lat + (esp[0] - lat) * g + dlat * f, lon + (esp[1] - lon) * g + dlon * f


def maqueta(t, p):
    """Cámara de la maqueta 3D: picado vertical que se endereza hasta quedar delante de la fachada. -> posición, hacia dónde mira, arriba"""
    s = min(max(t - T_MAQUETA, 0.0), T_FIN - T_MAQUETA)
    d = T_FIN - T_MAQUETA
    r0, r1, v0 = altura(T_MAQUETA), p.get("distancia", 30.0), _M[-2] * -1
    r = r0 * math.exp(-(v0 * s + (math.log(r0 / r1) - v0 * d) * (s / d) ** 2))
    fi = math.radians(90 - (90 - p.get("inclinacion", 7.0)) * suave(s / d * 1.04))
    k = suave(s / d * 1.5)
    fx, fy = p["fachada"]
    alto = p.get("mira", 7.0)
    c = (fx * k, fy * k, alto * k)
    g = math.radians(giro(t, p["rumbo"]))
    ad = (math.sin(g), math.cos(g), 0.0)
    pos = [c[i] + r * (-ad[i] * math.cos(fi) + (math.sin(fi) if i == 2 else 0)) for i in range(3)]
    mira = [ad[i] * math.cos(fi) - (math.sin(fi) if i == 2 else 0) for i in range(3)]
    arriba = [ad[i] * math.sin(fi) + (math.cos(fi) if i == 2 else 0) for i in range(3)]
    return pos, mira, arriba
