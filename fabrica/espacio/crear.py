"""Hace el reel de 15 s de una marca: del espacio a su tienda.

Uso: python crear.py <chollesla|recetas|voltio|brico> [--fecha AAAA-MM-DD] [--voz auto|gemini|edge] [--salida video.mp4] [--escena '{"ambiente": "noche"}']

El viaje realista (clips/madrid-*.mp4) y la música (clips/musica-*.flac) ya están hechos: cada día solo se generan la voz,
los subtítulos y el dibujo de la tienda. guiones.py decide, según la fecha y la marca, qué plaza, luz, sorpresa, gente y textos tocan."""
import argparse
import datetime
import json
import subprocess
import sys
import tempfile
from pathlib import Path

import numpy as np

AQUI = Path(__file__).resolve().parent
sys.path.insert(0, str(AQUI.parent / "motor"))
import guiones  # noqa: E402
import voz as motor_voz  # noqa: E402

SR, FPS, DURA, CORTE = 48000, 30, 15.0, 6.3
N = int(SR * DURA)
VENTANAS = (((0.12, 6.15), (0,)), ((6.6, 14.75), (1, 2)))   # segundos y frases: la voz del viaje y la de la tienda
PAUSA = .16
rng = np.random.default_rng(8)


def ff(*a, entrada=None):
    return subprocess.run(["ffmpeg", "-y", "-v", "error", *map(str, a)], input=entrada, stdout=subprocess.PIPE, check=True).stdout


def leer(ruta, filtro="anull", canales=2):
    x = np.frombuffer(ff("-i", ruta, "-af", filtro, "-f", "f32le", "-ac", canales, "-ar", SR, "-"), np.float32)
    return x.reshape(-1, canales).copy()


def paso_banda(x, f0, f1, orden=2):
    from scipy.signal import butter, sosfilt
    return sosfilt(butter(orden, [f0, f1], "bandpass", fs=SR, output="sos"), x)


# --- efectos, sintetizados
def soplido(dur, f0, f1, forma):
    """Viento cuyo tono sube de f0 a f1; forma(u) es el volumen."""
    n = int(dur * SR)
    u, x, bl = np.linspace(0, 1, n), np.zeros(n), 2048
    r = rng.standard_normal(n + 4 * bl)
    ven = np.hanning(bl)
    for i in range(0, n - bl, bl // 2):
        f = f0 * (f1 / f0) ** (i / n)
        esp = np.fft.rfft(r[i:i + bl] * ven)
        k = np.fft.rfftfreq(bl, 1 / SR)
        x[i:i + bl] += np.fft.irfft(esp * np.exp(-(np.log((k + 1) / f) / 0.55) ** 2)) * ven
    return x / (np.abs(x).max() + 1e-9) * forma(u)


def tono(f, dur, caida, arm=(1,)):
    t = np.arange(int(dur * SR)) / SR
    return sum(a * np.sin(2 * np.pi * f * (k + 1) * t) for k, a in enumerate(arm)) * np.exp(-t * caida) * np.minimum(1, t * 400)


def efectos(t_telegram):
    m = np.zeros((N, 2))

    def pon(t, x, v, pan=0.0):
        i = int(t * SR)
        x = np.asarray(x)[: max(0, N - i)]
        m[i:i + len(x), 0] += x * v * min(1, 1 - pan)
        m[i:i + len(x), 1] += x * v * min(1, 1 + pan)

    pon(0.45, soplido(2.0, 140, 900, lambda u: np.sin(np.pi * u) ** 1.5), .30)
    pon(2.35, soplido(3.95, 180, 3600, lambda u: u ** 2.2 * (1 - np.clip((u - .96) / .04, 0, 1))), .62)
    for t, pan in ((3.45, -.5), (3.8, .5), (4.15, -.3), (4.45, .3)):   # nubes que pasan rozando
        pon(t, soplido(.42, 900, 300, lambda u: np.sin(np.pi * u) ** 2), .30, pan)
    t = np.arange(int(1.2 * SR)) / SR                                  # golpe al convertirse en dibujo
    pon(CORTE, np.sin(2 * np.pi * (46 * t + 5 * (1 - np.exp(-18 * t)))) * np.exp(-4.5 * t), .55)
    t = np.arange(int(.5 * SR)) / SR                                   # muelle
    pon(CORTE + .10, np.sin(2 * np.pi * (260 * t + 380 * t * t + 9 * np.sin(2 * np.pi * 21 * t) * np.exp(-5 * t))) * np.exp(-6 * t), .16)
    for k, v in enumerate((1, .1, 1, .2, 0, 1, .4, 1, 1)):             # chisporroteo del neón
        t0 = CORTE + .45 + k * .5 / 9
        zum = paso_banda(np.sign(np.sin(2 * np.pi * 100 * np.arange(int(.055 * SR)) / SR)) + .5 * rng.standard_normal(int(.055 * SR)), 300, 5000)
        pon(t0, zum, .12 * v)
        if v > .5:
            pon(t0, paso_banda(rng.standard_normal(700), 2500, 11000) * np.exp(-np.arange(700) / 110), .20)
    pon(CORTE + 1.30, tono(880, .5, 9, (1, .3)), .13)
    pon(CORTE + 1.38, tono(1318.5, .7, 7, (1, .3)), .13)
    for a in (CORTE + .3 + 890 / 205, CORTE + 3.2 + 760 / 205):        # campanilla de la puerta
        pon(a - .3, tono(2093, .6, 7, (1, 0, .35)), .10, .3)
        pon(a - .17, tono(1661, .8, 6, (1, 0, .35)), .10, .3)
    n = int(2.4 * SR)                                                  # coche eléctrico que pasa
    u = np.linspace(-1, 1, n)
    f = 330 - 60 * np.tanh(u * 5)
    motor = np.sin(2 * np.pi * np.cumsum(f) / SR) * .25 + paso_banda(rng.standard_normal(n), 250, 1400) * .8
    env = np.exp(-(u / .33) ** 2)
    i = int((CORTE + 1.05) * SR)
    m[i:i + n, 0] += motor * env * .12 * (1 - u) / 2 * 1.6
    m[i:i + n, 1] += motor * env * .12 * (1 + u) / 2 * 1.6
    if t_telegram:
        pon(t_telegram, tono(1046.5, .25, 14, (1, .2)), .12)
        pon(t_telegram + .09, tono(1568, .5, 9, (1, .2)), .12)
    return m


def acortar_pausas(m, tiempos, tope=.20):
    """Deja las pausas de dentro de la frase en `tope` segundos y recoloca las palabras."""
    sobra = [(a + tope / 2, b - tope / 2) for a, b in motor_voz.silencios(m, tope + .04)[0]]
    movido = lambda t: t - sum(max(0.0, min(t, b) - a) for a, b in sobra)
    sale, pos = m[:0], 0
    for a, b in sobra:
        sale.extend(m[pos:int(a * motor_voz.SR)])
        pos = int(b * motor_voz.SR)
    sale.extend(m[pos:])
    return sale, [(movido(t), max(.05, movido(t + d) - movido(t))) for t, d in tiempos]


def leer_guion(marca, guion, proveedor, tmp):
    """-> frases con su audio y el tiempo de cada palabra, y cuánto hay que acelerar cada tramo para que quepa."""
    g = {"voces": {"a": {**marca["voz"], "estilo": marca["voz"]["estilo"] + " Ritmo rápido, sin pausas largas.", "rate": "+16%", "ritmo": 1.08}},
         "lineas": [{"id": k, "voz": "a", "texto": guion[k]} for k in ("viaje", "tienda", "cierre")]}
    audios, _, dudas = {"gemini": motor_voz.con_gemini, "edge": motor_voz.con_edge}[proveedor](g, tmp)
    for d in dudas:
        print("  aviso:", d)
    frases = []
    for i, l in enumerate(g["lineas"]):
        m, tiempos = audios[i]
        tiempos = tiempos or motor_voz.estimar(m, motor_voz.hablado(l["texto"]))
        frases.append((l["texto"], *acortar_pausas(m, tiempos)))
    ritmos = []
    for (ini, fin), nums in VENTANAS:
        largo = sum(len(frases[i][1]) for i in nums) / motor_voz.SR + PAUSA * (len(nums) - 1)
        ritmos.append(max(1.0, largo / (fin - ini)))
    print("voz %s, ritmo ×%.2f y ×%.2f" % (proveedor, *ritmos))
    if max(ritmos) > 1.25:
        raise motor_voz.ErrorVoz("el texto no cabe (habría que acelerarlo ×%.2f)" % max(ritmos))
    return frases, ritmos


def crear_voz(marca, guion, proveedor, tmp):
    """-> pista de voz (mono) y palabras con su tiempo, ya colocadas en el vídeo."""
    for nombre in {"auto": ("gemini", "edge")}.get(proveedor, (proveedor,)):
        try:
            frases, ritmos = leer_guion(marca, guion, nombre, tmp)
            break
        except motor_voz.ErrorVoz as e:
            print("  voz %s no disponible: %s" % (nombre, e))
    else:
        raise RuntimeError("no se ha podido generar la voz")
    pista, lineas = np.zeros(N), []
    for ((ini, _), nums), k in zip(VENTANAS, ritmos):
        t = ini
        for i in nums:
            texto, crudo, tiempos = frases[i]
            wav = tmp / ("linea%d.wav" % i)
            motor_voz.guardar(wav, crudo)
            a = int(t * SR)
            x = leer(wav, "atempo=%.4f" % k, 1)[: N - a, 0]
            pista[a:a + len(x)] += x
            palabras, j = [], 0
            for visto, n in motor_voz.fichas(texto):
                p = tiempos[j:j + n]
                palabras.append({"t": round(t + p[0][0] / k, 3), "f": round(t + (p[-1][0] + p[-1][1]) / k, 3), "w": visto})
                j += n
            lineas.append(palabras)
            t += len(x) / SR + PAUSA / k
    return pista, lineas


def agrupar(lineas):
    """Subtítulos de dos o tres palabras cortas."""
    sale = []
    for palabras in lineas:
        gr = []
        for p in palabras:
            if gr and (len(gr) == 3 or sum(len(q["w"]) + 1 for q in gr) + len(p["w"]) > 17 or gr[-1]["w"][-1] in ".,!?…:"):
                sale.append(gr)
                gr = []
            gr.append(p)
        sale.append(gr)
    return [{"t0": q[0]["t"], "t1": q[-1]["f"], "palabras": [{"t": p["t"], "w": p["w"]} for p in q]} for q in sale]


def mezclar(voz, t_telegram, musica, destino, tmp):
    nivel = np.sqrt(np.mean(voz[np.abs(voz) > .01] ** 2))
    voz = np.tanh(voz / nivel * .17 * 1.2) / 1.2
    mus = leer(AQUI / "clips" / ("musica-%d.flac" % musica))[:N]
    mus = np.vstack([mus, np.zeros((N - len(mus), 2))])
    env = np.convolve(np.abs(voz), np.ones(4800) / 4800, "same")      # la música se aparta cuando hay voz
    aparta = 1 - .52 * np.clip(np.convolve(np.clip(env / .05, 0, 1), np.ones(7200) / 7200, "same"), 0, 1)
    mus = mus * aparta[:, None] * np.where(np.arange(N) / SR < CORTE, .62, .50)[:, None]
    x = np.repeat(voz[:, None], 2, 1) + mus + efectos(t_telegram) * .8
    x = np.tanh(x * 1.1) / 1.1
    crudo = tmp / "mezcla.wav"
    ff("-f", "f32le", "-ar", SR, "-ac", 2, "-i", "-", crudo, entrada=x.astype(np.float32).tobytes())
    med = subprocess.run(["ffmpeg", "-hide_banner", "-i", str(crudo), "-af", "loudnorm=I=-14:TP=-1.2:LRA=11:print_format=json", "-f", "null", "-"],
                         capture_output=True, text=True).stderr
    d = json.JSONDecoder().raw_decode(med[med.rindex("{"):])[0]
    ff("-i", crudo, "-af", "loudnorm=I=-14:TP=-1.2:LRA=11:linear=true:measured_I=%(input_i)s:measured_TP=%(input_tp)s:measured_LRA=%(input_lra)s:"
       "measured_thresh=%(input_thresh)s:offset=%(target_offset)s" % d, "-ar", SR, destino)


def crear(clave, fecha, salida, proveedor="auto", cambios=None):
    """Genera el vídeo de esa marca y ese día. -> guion y escena usados (para los textos de las redes)."""
    marca = json.loads((AQUI / "marcas.json").read_text(encoding="utf-8"))[clave]
    guion, escena = guiones.del_dia(clave, marca, fecha)
    escena.update(cambios or {})
    print(clave, fecha, escena, guion["rotulo"][0])
    for lista in ("viajes", "tiendas", "cierres"):
        marca.pop(lista)
    with tempfile.TemporaryDirectory() as d:
        tmp = Path(d)
        for s in ("real", "sale"):
            (tmp / s).mkdir()
        voz, lineas = crear_voz(marca, guion, proveedor, tmp)
        t_tel = next((p["t"] for q in lineas[1:] for p in q if "telegram" in p["w"].lower()), None)
        mezclar(voz, t_tel, escena["musica"], tmp / "audio.wav", tmp)
        ultimo = int((CORTE + .5) * FPS)
        ff("-i", AQUI / "clips" / ("madrid-%s.mp4" % escena["lugar"]), "-frames:v", ultimo + 1, "-start_number", 0, "-q:v", 2, tmp / "real" / "%04d.jpg")
        datos = {"marca": marca, "escena": escena, "fps": FPS, "corte": CORTE, "ultimo_real": ultimo, "fotogramas": int(DURA * FPS), "t_telegram": t_tel, "grupos": agrupar(lineas),
                 "rotulo": {"hasta": 2.3, "lineas": [{"t": guion["rotulo"][0], "tam": 112}, {"t": guion["rotulo"][1], "tam": 66, "fondo": marca["toldo"]}]}}
        (tmp / "datos.json").write_text(json.dumps(datos, ensure_ascii=False), encoding="utf-8")
        procs = [subprocess.Popen(["node", str(AQUI / "reel.js"), str(tmp / "datos.json"), str(tmp / "real"), str(tmp / "sale"), str(k), "3"]) for k in range(3)]
        if any([q.wait() for q in procs]):
            raise RuntimeError("el dibujo ha fallado")
        ff("-framerate", FPS, "-i", tmp / "sale" / "%04d.jpg", "-i", tmp / "audio.wav", "-vf", "scale=in_range=pc:out_range=tv:out_color_matrix=bt709,format=yuv420p",
           "-c:v", "libx264", "-preset", "medium", "-crf", 18, "-maxrate", "14M", "-bufsize", "20M", "-profile:v", "high", "-colorspace", "bt709", "-color_primaries", "bt709",
           "-color_trc", "bt709", "-c:a", "aac", "-b:a", "192k", "-t", DURA, "-movflags", "+faststart", salida)
    print("listo:", salida, round(Path(salida).stat().st_size / 1e6, 1), "MB")
    return guion, escena


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("marca", choices=guiones.MARCAS)
    ap.add_argument("--fecha", type=datetime.date.fromisoformat, default=datetime.date.today())
    ap.add_argument("--voz", default="auto")
    ap.add_argument("--salida")
    ap.add_argument("--escena", type=json.loads)
    a = ap.parse_args()
    crear(a.marca, a.fecha, a.salida or "espacio-%s-%s.mp4" % (a.marca, a.fecha), a.voz, a.escena)


if __name__ == "__main__":
    main()
