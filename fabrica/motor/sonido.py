"""Música y efectos sintetizados (sin derechos de terceros) y mezcla con la voz -> build/audio.wav"""
import json
import subprocess
import wave

import numpy as np

SR = 44100
OBJETIVO = 9.0  # dB de la voz sobre el fondo que busca la mezcla (la revisión exige 8)
RNG = np.random.RandomState(2026)
TAU = 2 * np.pi


def hz(m):
    return 440.0 * 2 ** ((m - 69) / 12.0)


def t_(d):
    return np.arange(int(d * SR)) / SR


def poner(mez, t0, s, v=1.0):
    i = int(t0 * SR)
    if i >= len(mez) or i + len(s) <= 0:
        return
    a = max(0, -i)
    n = min(len(s), len(mez) - i)
    mez[i + a:i + n] += s[a:n] * v


def ruido(d, suave=1):
    s = RNG.uniform(-1, 1, int(d * SR))
    return np.convolve(s, np.ones(suave) / suave, mode="same") * np.sqrt(suave) if suave > 1 else s


def env(t, d, a=0.01, s=0.05):
    return np.minimum(1, t / a) * np.clip((d - t) / s, 0, 1)


# ---- instrumentos
def pluck(m, d=0.35, caida=13):
    t, f = t_(d), hz(m)
    return (np.sin(TAU * f * t) + 0.35 * np.sin(2 * TAU * f * t) + 0.12 * np.sin(3 * TAU * f * t)) * np.exp(-t * caida) * np.minimum(1, t * 400)


def bajo(m, d=0.4):
    t, f = t_(d), hz(m)
    return (np.sin(TAU * f * t) + 0.25 * np.sin(2 * TAU * f * t)) * np.exp(-t * 6) * np.minimum(1, t * 300)


def sierra(m, d, armonicos=7):
    t, f = t_(d), hz(m)
    return sum(np.sin(TAU * f * k * t) / k for k in range(1, armonicos)) * 0.5


def colchon(notas, d):
    t = t_(d)
    s = sum(np.sin(TAU * hz(n) * t) + 0.6 * np.sin(TAU * hz(n) * 1.004 * t) + 0.2 * np.sin(2 * TAU * hz(n) * t) for n in notas)
    return s / len(notas) * env(t, d, 0.25, 0.3)


def cuerda(m, d):
    t = t_(d)
    return sierra(m, d) * env(t, d, 0.02, 0.06) * np.exp(-t * 3)


def bombo():
    t = t_(0.18)
    return np.sin(TAU * (90 * t - 150 * t * t)) * np.exp(-t * 22)


def timbal():
    t = t_(0.6)
    return (np.sin(TAU * (75 * t - 30 * t * t)) + 0.25 * ruido(0.6, 30)) * np.exp(-t * 7)


def chas():
    t = t_(0.09)
    return np.diff(np.append(ruido(0.09), 0)) * np.exp(-t * 55)


def caja():
    t = t_(0.16)
    return (ruido(0.16, 2) * 0.6 + 0.5 * np.sin(TAU * 190 * t)) * np.exp(-t * 24)


def campana(base=88, d=0.9):
    t = t_(d)
    return sum(np.sin(TAU * hz(base + k) * t) for k in (0, 7, 12)) / 3 * np.exp(-t * 5)


# ---- efectos
def _golpe():
    t = t_(0.8)
    return (np.sin(TAU * (55 * t - 12 * t * t)) + ruido(0.8, 40) * 0.3) * np.exp(-t * 5)


def _subida():
    t, d = t_(1.1), 1.1
    return np.sin(TAU * (180 * t + 260 * t * t)) * (t / d) ** 2 * 0.6 + ruido(d, 6) * (t / d) ** 3 * 0.25


def _disco():
    t = t_(0.5)
    return np.sin(TAU * np.cumsum(500 + 420 * np.sin(TAU * 7 * t)) / SR) * np.exp(-t * 6) * 0.7 + ruido(0.5, 3) * np.exp(-t * 14) * 0.5


def _serie(pares, d):
    s = np.zeros(int(d * SR))
    for t0, x, v in pares:
        poner(s, t0, x, v)
    return s


def _boing():
    t = t_(0.6)
    return np.sin(TAU * np.cumsum(170 + 120 * np.exp(-t * 4) * np.sin(TAU * 14 * t)) / SR) * np.exp(-t * 5)


def _insecto(d=1.1):
    t = t_(d)
    fase = TAU * np.cumsum(205 + 26 * np.sin(TAU * 3.1 * t)) / SR
    return sum(np.sin(fase * k) / k for k in range(1, 8)) * 0.45 * np.sin(np.pi * t / d) ** 0.7


def _viento(d=1.6):
    t = t_(d)
    return ruido(d, 60) * np.sin(np.pi * t / d) * (0.7 + 0.3 * np.sin(TAU * 2 * t))


def _explosion():
    t = t_(1.5)
    return (ruido(1.5, 45) * 0.8 + np.sin(TAU * (48 * t - 8 * t * t))) * np.exp(-t * 3) * np.minimum(1, t * 300)


def _alarma():
    t = t_(0.9)
    return np.sign(np.sin(TAU * np.where((t * 4) % 1 < 0.5, 780, 590) * t)) * 0.22 * env(t, 0.9)


def _error():
    t = t_(0.5)
    return (sierra(44, 0.5) + sierra(45, 0.5)) * 0.5 * env(t, 0.5)


def _laser():
    t = t_(0.35)
    return np.sin(TAU * (1900 * t - 2300 * t * t)) * np.exp(-t * 9)


def _cristal():
    return _serie([(RNG.uniform(0, 0.25), campana(int(RNG.randint(92, 108)), 0.4), 0.5) for _ in range(12)], 0.8) + _serie([(0, ruido(0.2) * np.exp(-t_(0.2) * 22), 0.5)], 0.8)


def _whoosh(d=0.3):
    t = t_(d)
    return ruido(d, 14) * np.sin(np.pi * t / d) ** 2 * 0.6


def _pop():
    t = t_(0.12)
    return np.sin(TAU * (380 * t + 2600 * t * t)) * np.exp(-t * 30)


def _clic():
    t = t_(0.05)
    return (np.sin(TAU * 1900 * t) + ruido(0.05) * 0.6) * np.exp(-t * 130)


EFECTOS = {
    "whoosh": _whoosh, "pop": _pop, "clic": _clic, "golpe": _golpe, "subida": _subida, "disco": _disco, "boing": _boing,
    "insecto": _insecto, "viento": _viento, "explosion": _explosion, "alarma": _alarma, "error": _error, "laser": _laser,
    "cristal": _cristal, "campana": campana,
    "brillo": lambda: _serie([(i * 0.06, campana(84 + k, 0.5), 0.5) for i, k in enumerate((0, 4, 7, 12, 16))], 0.9),
    "risa": lambda: _serie([(k * 0.14, pluck(76 - k * 2, 0.12), 0.8) for k in range(5)], 0.9),
    "latido": lambda: _serie([(0, bombo(), 1), (0.22, bombo(), 0.6)], 0.6),
    "tictac": lambda: _serie([(i * 0.25, _clic(), 0.8 if i % 2 else 0.5) for i in range(6)], 1.6),
    "tecleo": lambda: _serie([(i * 0.07 + RNG.uniform(0, 0.03), _clic(), RNG.uniform(0.3, 0.7)) for i in range(12)], 1.1),
    "pasos": lambda: _serie([(i * 0.2, bombo(), 0.5) for i in range(5)], 1.1),
    "caja_registradora": lambda: _serie([(0, _clic(), 0.8), (0.07, caja(), 0.4), (0.16, campana(95, 0.8), 0.9)], 1.1),
    "aplausos": lambda: _serie([(RNG.uniform(0, 1.5) ** 1.1, chas(), RNG.uniform(0.2, 0.6)) for _ in range(150)], 2.0),
    "redoble": lambda: _serie([(i * 0.05, caja(), 0.15 + 0.022 * i) for i in range(20)], 1.2),
    "burbujas": lambda: _serie([(i * 0.11, _pop(), 0.4 + 0.3 * (i % 2)) for i in range(7)], 1.0),
    "trompeta_triste": lambda: _serie([(i * 0.3, cuerda(n, 0.28 if i < 3 else 0.9), 0.8) for i, n in enumerate((62, 61, 60, 59))], 1.9),
    "fanfarria": lambda: _serie([(a, cuerda(n, d), 0.6) for a, n, d in ((0, 67, 0.13), (0.14, 67, 0.13), (0.28, 67, 0.13), (0.42, 72, 0.7), (0.42, 76, 0.7))], 1.2),
}

# ---- estilos: pulsos por minuto y acordes (raíz del bajo, notas)
MENOR = [(45, (69, 72, 76)), (41, (65, 69, 72)), (43, (67, 71, 74)), (40, (64, 68, 71))]
MAYOR = [(48, (72, 76, 79)), (43, (71, 74, 79)), (45, (72, 76, 81)), (41, (72, 77, 81))]
EPICO = [(38, (62, 65, 69)), (46, (62, 65, 70)), (41, (60, 65, 69)), (36, (60, 64, 67))]
DULCE = [(41, (65, 69, 72, 76)), (40, (64, 67, 71, 76)), (38, (62, 65, 69, 72)), (43, (62, 67, 71, 74))]
ESTILOS = {"intriga": (112, MENOR), "alegre": (118, MAYOR), "comica": (126, MAYOR), "epica": (104, EPICO), "misterio": (84, MENOR),
           "electronica": (122, EPICO), "triste": (76, DULCE), "tension": (100, MENOR), "aventura": (132, EPICO), "calma": (88, DULCE),
           "silencio": (60, MENOR)}


def musica(estilo, dur, semilla):
    az = np.random.RandomState(semilla)
    bpm, acordes = ESTILOS[estilo]
    beat, tr = 60 / (bpm * az.uniform(0.95, 1.06)), int(az.randint(-3, 4))
    giro = int(az.randint(0, 3))
    m, t, n = np.zeros(int(dur * SR) + 1), 0.0, 0
    while t < dur and estilo != "silencio":
        raiz, notas = acordes[(n // 4) % 4]
        raiz, notas = raiz + tr, [x + tr for x in notas]
        nt = lambda k: notas[(k + giro) % len(notas)]
        if estilo in ("intriga", "alegre"):
            poner(m, t, bajo(raiz if n % 2 == 0 else raiz + 7), 0.55)
            poner(m, t + beat / 2, pluck(nt(n)), 0.3)
            poner(m, t + beat * 0.75, pluck(nt(n + 1)), 0.2)
            poner(m, t + beat / 2, chas(), 0.15 if estilo == "alegre" else 0.1)
            if estilo == "alegre":
                poner(m, t, bombo(), 0.5)
        elif estilo == "comica":
            poner(m, t, bajo(raiz if n % 2 == 0 else raiz - 5, 0.25), 0.7)
            for x in notas[:3]:
                poner(m, t + beat / 2, pluck(x - 12, 0.14, 24), 0.22)
            if n % 4 in (1, 3):
                poner(m, t, pluck(nt(n) + 12, 0.2, 18), 0.22)
                poner(m, t + beat / 4, pluck(nt(n + 2) + 12, 0.2, 18), 0.18)
        elif estilo in ("epica", "aventura"):
            if n % 4 == 0:
                poner(m, t, colchon([raiz + 12] + notas, beat * 4.1), 0.3)
                poner(m, t, timbal(), 0.9)
            if n % 4 == 3:
                poner(m, t, timbal(), 0.5)
                poner(m, t + beat / 2, timbal(), 0.6)
            for k in range(2 if estilo == "epica" else 4):
                d = beat / (2 if estilo == "epica" else 4)
                poner(m, t + k * d, cuerda((raiz + 12 if k % 2 == 0 else nt(n + k) - 12), d * 0.95), 0.3)
            if estilo == "aventura":
                poner(m, t + beat / 2, caja(), 0.3)
                if n % 2 == 0:
                    poner(m, t, pluck(nt(n // 2) + 12, 0.5, 6), 0.25)
        elif estilo == "misterio":
            if n % 4 == 0:
                poner(m, t, colchon([raiz - 12, raiz, notas[0] - 12], beat * 4.2), 0.4)
            if n % 2 == giro % 2:
                poner(m, t, campana(nt(n) + 12, 1.4), 0.16)
        elif estilo == "electronica":
            poner(m, t, bombo(), 0.75)
            poner(m, t + beat / 2, chas(), 0.25)
            if n % 2:
                poner(m, t, caja(), 0.3)
            for k in range(4):
                poner(m, t + k * beat / 4, pluck(nt(n + k) + (12 if k == 3 else 0), 0.16, 20), 0.26)
                if k != 0:
                    poner(m, t + k * beat / 4, cuerda(raiz, beat / 4.5), 0.35)
        elif estilo in ("triste", "calma"):
            if n % 4 == 0:
                poner(m, t, colchon([raiz] + notas[:2], beat * 4.2), 0.25)
                poner(m, t, pluck(raiz, 1.8, 2), 0.35)
            poner(m, t, pluck(nt(n), 1.6, 3), 0.26)
            if estilo == "calma" or n % 2:
                poner(m, t + beat / 2, pluck(nt(n + 2) + 12, 1.2, 4), 0.16)
        elif estilo == "tension":
            if n % 4 == 0:
                poner(m, t, colchon([raiz - 12, raiz - 11 + 12], beat * 4.2), 0.3)
                poner(m, t, bombo(), 0.8)
                poner(m, t + 0.22, bombo(), 0.5)
            poner(m, t, _clic(), 0.12)
            poner(m, t + beat / 2, cuerda(raiz + 12 + (1 if n % 4 == 3 else 0), beat / 3), 0.25)
        n += 1
        t += beat
    m *= 0.22 / max(0.02, np.sqrt(np.mean(m ** 2)))  # todos los estilos suenan igual de fuerte
    x = np.arange(len(m)) / SR
    return m * np.minimum(1, x / 0.08) * np.clip((dur - x) / 0.12, 0, 1)


def automaticos(tl):
    """Efectos que salen solos de lo que pasa en pantalla."""
    sale, previo = [], None
    for i, p in enumerate(tl["planos"]):
        if i:
            sale.append((p["t"] - 0.1, "whoosh", 0.34 if p["decorado"] != previo else 0.2))
        previo = p["decorado"]
        for r in p.get("rotulos", []):
            sale.append((r["t"] + (0.12 if r.get("estilo") == "sello" else 0), "golpe" if r.get("estilo") == "sello" else "pop", 0.45))
        for e in p.get("efectos", []):
            if e["tipo"] in ("destello", "temblor", "confeti"):
                sale.append((e["t"], {"destello": "brillo", "temblor": "golpe", "confeti": "aplausos"}[e["tipo"]], 0.4))
        for o in p.get("actores", []) + p.get("objetos", []):
            for a in (o["anim"] if isinstance(o.get("anim"), list) else [o.get("anim") or ""]):
                if a == "cae":
                    sale.append((o["t"] + 0.4, "golpe", 0.4))
                elif a in ("aparece", "sube") and o["t"] > p["t"] + 0.15:
                    sale.append((o["t"], "pop", 0.35))
                elif a.startswith("entra_"):
                    sale.append((o["t"], "pasos", 0.2))
    limpios = []
    for x in sorted(sale, key=lambda q: (q[0], -q[2])):
        if not any(y[1] == x[1] and abs(y[0] - x[0]) < 0.12 for y in limpios):
            limpios.append(x)
    return limpios


def mezclar(build):
    tl = json.loads((build / "web" / "timeline.json").read_text(encoding="utf-8"))
    n = int(tl["dur"] * SR)
    voz = np.zeros(n)
    for i, l in enumerate(tl["lineas"]):
        with wave.open(str(build / "voz" / ("%02d.wav" % i)), "rb") as f:
            sr, s = f.getframerate(), np.frombuffer(f.readframes(f.getnframes()), np.int16) / 32768.0
        # float64 obligatorio: con enteros de 32 bits, la posición se desborda a los 2 s y la voz se corta y se repite
        s = np.interp(np.arange(int(len(s) * SR / sr), dtype=np.float64) * (sr / SR), np.arange(len(s)), s)
        fuerte = np.abs(s) > 0.03
        if fuerte.any():
            s = s * min(4.0, 0.16 / np.sqrt(np.mean(s[fuerte] ** 2)))  # iguala el volumen de las frases
        poner(voz, l["t0"], s)
    mus = np.zeros(n)
    tramos = tl["musica"]
    for k, tr in enumerate(tramos):
        fin = tramos[k + 1]["t"] if k + 1 < len(tramos) else tl["dur"]
        if fin > tr["t"]:
            poner(mus, tr["t"], musica(tr["estilo"], fin - tr["t"], tl["semilla"] + k), tr.get("vol", 1.0))
    paso = SR // 50  # la música baja cuando hay voz
    tr = voz[:n // paso * paso].reshape(-1, paso)
    hay = np.convolve((np.sqrt((tr ** 2).mean(axis=1)) > 0.015).astype(float), np.ones(15) / 15, mode="same")
    hablan = np.interp(np.arange(n), np.arange(len(hay)) * paso, np.clip(hay * 1.6, 0, 1))
    ganancia = 0.30 - 0.23 * hablan
    efe = np.zeros(n)
    sonidos = automaticos(tl) + [(s["t"], s["tipo"], s.get("vol", 0.5)) for p in tl["planos"] for s in p.get("sonidos", [])]
    for t, tipo, vol in sonidos:
        x = EFECTOS[tipo]()
        poner(efe, t, x / max(0.05, np.abs(x).max()), vol * 0.55)
    fondo, claridad = mus * ganancia + efe * (1 - 0.72 * hablan), {}

    def ventaja(l):  # cuántos dB suena la voz por encima de música y efectos
        a, b = int(l["t0"] * SR), int(l["t1"] * SR)
        return float(20 * np.log10((np.sqrt(np.mean(voz[a:b] ** 2)) + 1e-9) / (np.sqrt(np.mean(fondo[a:b] ** 2)) + 1e-9)))

    baja, ajustes = np.ones(n // paso + 2), []
    for l in tl["lineas"]:  # solo en las frases donde la voz no destaca bastante, se baja el fondo lo justo
        falta = OBJETIVO - ventaja(l)
        if falta > 0:
            a, b = max(0, int((l["t0"] - 0.2) * SR / paso)), int((l["t1"] + 0.2) * SR / paso) + 1
            baja[a:b] = np.minimum(baja[a:b], 10 ** (-falta / 20))
            ajustes.append("%s (-%.1f dB)" % (l["id"], falta))
    if ajustes:
        suave = np.convolve(np.pad(baja, 4, mode="edge"), np.ones(9) / 9, mode="valid")  # sin saltos bruscos
        fondo = fondo * np.interp(np.arange(n), np.arange(len(suave), dtype=np.float64) * paso, suave)
        print("fondo bajado solo en:", ", ".join(ajustes))
    for l in tl["lineas"]:
        claridad[l["id"]] = round(ventaja(l), 1)
    (build / "claridad.json").write_text(json.dumps(claridad), encoding="utf-8")
    total = np.tanh((voz + fondo) * 1.1)
    total *= np.clip((tl["dur"] - np.arange(n) / SR) / 0.35, 0, 1)
    with wave.open(str(build / "audio.wav"), "wb") as f:
        f.setnchannels(1)
        f.setsampwidth(2)
        f.setframerate(SR)
        f.writeframes((np.clip(total / max(0.3, np.abs(total).max()) * 0.95, -1, 1) * 32767).astype(np.int16).tobytes())
    return len(sonidos)


def comprobar_voz(video, build, ff):
    """Busca cada trozo de voz original en el audio del vídeo acabado. -> (fallos, peor parecido, peor claridad en dB)"""
    sr = 24000
    crudo = subprocess.run([ff, "-v", "error", "-i", str(video), "-f", "s16le", "-ac", "1", "-ar", str(sr), "-"],
                           stdout=subprocess.PIPE, check=True).stdout
    final = np.diff(np.frombuffer(crudo, np.int16).astype(np.float64))  # la diferencia resalta la voz frente a los graves
    tl = json.loads((build / "web" / "timeline.json").read_text(encoding="utf-8"))
    margen, largo, fallos, peor = int(0.1 * sr), int(0.8 * sr), [], 1.0
    for i, l in enumerate(tl["lineas"]):
        with wave.open(str(build / "voz" / ("%02d.wav" % i)), "rb") as f:
            v = np.diff(np.frombuffer(f.readframes(f.getnframes()), np.int16).astype(np.float64))
        nivel, malos, total = np.sqrt(np.mean(v ** 2)), [], 0
        for a in range(0, max(1, len(v) - largo // 2), largo):
            y = v[a:a + largo]
            if np.sqrt(np.mean(y ** 2)) < nivel * 0.3:
                continue  # pausa dentro de la frase
            total += 1
            ini = int(l["t0"] * sr) + a
            x = final[max(0, ini - margen):ini + len(y) + margen]
            if len(x) < len(y):
                malos.append(round(l["t0"] + a / sr, 1))
                peor = 0.0
                continue
            n = 1 << (len(x) + len(y)).bit_length()
            c = np.fft.irfft(np.fft.rfft(x, n) * np.conj(np.fft.rfft(y, n)), n)[:len(x) - len(y) + 1]
            k = int(c.argmax())
            parecido = float(c[k] / (np.sqrt(np.sum(x[k:k + len(y)] ** 2) * np.sum(y ** 2)) + 1e-9))
            peor = min(peor, parecido)
            if parecido < 0.45:
                malos.append(round(l["t0"] + a / sr, 1))
        if malos or not total:
            fallos.append("la voz de «%s» no suena bien en los segundos %s" % (l["id"], malos or l["t0"]))
    claridad = json.loads((build / "claridad.json").read_text(encoding="utf-8"))
    fallos += ["música o efectos demasiado altos en «%s» (la voz solo los supera en %.1f dB)" % (k, x) for k, x in claridad.items() if x < 8]
    return fallos, round(peor, 2), min(claridad.values())
