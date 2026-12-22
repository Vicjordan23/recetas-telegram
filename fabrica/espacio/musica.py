"""Banda sonora original del reel (compuesta para este vídeo, sin derechos de nadie).

Uso: python musica.py   -> clips/musica-0.flac, musica-1.flac y musica-2.flac (tres versiones, para que no suene siempre igual). Necesita fluidsynth y el banco libre FluidR3 (licencia MIT); se hace una sola vez.
Primer tramo: tensión de cuerdas y timbales mientras se cae del espacio. Después, una marchita alocada de comedia de dibujos.
"""
import struct
import subprocess
import tempfile
from pathlib import Path

AQUI = Path(__file__).resolve().parent
BANCO = "/usr/share/sounds/sf2/FluidR3_GM.sf2"
CORTE, DURA = 6.3, 15.0
PULSO = (14.62 - CORTE) / 24          # seis compases exactos y el golpe final
TIC = 960                             # tics por segundo (se escribe en segundos: 1 negra = 0,5 s)
eventos = []
# melodías en corcheas (None = silencio): saltarinas, con cromatismos de tropezón
MELODIAS = ([72, None, 69, 72, 77, None, 74, 72,   78, None, None, 81, 78, 74, 72, None,
             70, 74, 79, None, 78, 79, 74, 70,     72, 74, 76, 79, 82, None, 79, 76,
             77, None, 77, 81, 79, None, 76, 73,   74, 77, 82, 86, 83, 80, 79, 76],
            [72, 71, 72, 77, None, 81, None, 79,   78, None, 74, None, 72, 74, 78, 81,
             82, None, 79, None, 74, 73, 74, 79,   76, None, 79, 82, 79, 76, 74, 72,
             81, 77, None, 81, 79, 76, None, 73,   74, None, 77, None, 83, 82, 80, 76],
            [69, 72, None, 69, 72, 77, None, 81,   74, 78, None, 74, 78, 81, None, 84,
             82, 81, 79, 78, 79, None, 74, None,   84, 82, 79, 76, 72, None, 76, None,
             77, 81, 84, None, 81, 79, 76, None,   82, None, 77, 74, 80, None, 79, 76])
# (melodía, semitonos, instrumentos que la llevan)
VERSIONES = ((0, 0, (13, 71, 72)), (1, 2, (11, 64, 72)), (2, -2, (12, 56, 74)))


def nota(canal, n, t, d, v):
    eventos.append((t, 1, bytes((0x90 | canal, n, v))))
    eventos.append((t + d, 0, bytes((0x80 | canal, n, 0))))


def programa(canal, p, vol, pan=64):
    eventos.append((0, -1, bytes((0xC0 | canal, p))))
    for c, v in ((7, vol), (10, pan), (91, 45)):
        eventos.append((0, -1, bytes((0xB0 | canal, c, v))))


def crescendo(canal, a, b, v0, v1):
    for k in range(41):
        eventos.append((a + (b - a) * k / 40, -1, bytes((0xB0 | canal, 11, round(v0 + (v1 - v0) * k / 40)))))


def espacio():
    programa(0, 48, 100)              # cuerdas
    programa(1, 44, 96)               # trémolo
    programa(2, 47, 118)              # timbales
    programa(3, 46, 90, 90)           # arpa
    programa(4, 91, 88)               # colchón
    programa(5, 9, 80, 40)            # campanitas
    for n in (38, 50, 57):
        nota(4, n, 0, CORTE, 70)
        nota(0, n, 0, CORTE - .05, 62)
    crescendo(0, 0, CORTE, 45, 120)
    crescendo(1, 1.4, CORTE, 25, 127)
    for i, n in enumerate((74, 81, 77, 86)):
        nota(5, n, .15 + i * .28, .9, 58)
    acordes = ((62, 65), (63, 67), (65, 68), (66, 70), (67, 72), (69, 73), (71, 76), (72, 79))
    t, d = 1.5, .92
    for a in acordes:
        d2 = min(d, CORTE - t)
        for n in a:
            nota(1, n, t, d2, 88)
        nota(2, 38, t, .5, 92)
        t += d2
        d *= .86
    t, d = 4.0, .16
    while t < CORTE - .06:            # redoble que acelera
        nota(2, 38 if t < 5.4 else 41, t, .2, min(124, int(55 + (t - 4) * 30)))
        t += d
        d = max(.055, d * .95)
    for k in range(20):
        nota(3, 60 + [0, 2, 4, 5, 7, 9, 11][k % 7] + 12 * (k // 7), CORTE - .62 + k * .031, .4, 92)


def comedia(melodia, tono, solistas):
    primero = len(eventos)
    p = lambda b: CORTE + b * PULSO
    programa(6, solistas[0], 112, 78)  # xilófono, vibráfono o marimba
    programa(7, solistas[1], 96, 50)   # clarinete, saxo o trompeta
    programa(8, 58, 115)              # tuba
    programa(10, 45, 104, 84)         # pizzicato
    programa(11, 61, 96, 40)          # metales
    programa(12, 70, 92, 58)          # fagot
    programa(13, solistas[2], 92, 88)  # flautín o flauta dulce
    #        fa          re7            sol m          do7          fa · la7      re m · fa7    si b · si dis  do7
    acordes = {0: (41, (57, 60, 65)), 4: (38, (57, 60, 66)), 8: (43, (58, 62, 67)), 12: (36, (58, 60, 64)),
               16: (41, (57, 60, 65)), 18: (45, (57, 61, 67)), 20: (46, (58, 62, 65)), 22: (47, (59, 62, 68)), 23: (36, (58, 60, 64))}
    ac = None
    for b in range(24):
        ac = acordes.get(b, ac)
        baja = ac[0] if b % 2 == 0 or b >= 20 else (ac[0] - 5 if ac[0] > 38 else ac[0] + 7)
        nota(8, baja, p(b), PULSO * .55, 104)
        for n in ac[1]:
            nota(10, n, p(b + .5), PULSO * .3, 92)
    m = MELODIAS[melodia]
    for i, n in enumerate(m):
        if n:
            nota(6, n + 12, p(i / 2), PULSO * .3, 104)
            nota(7, n, p(i / 2), PULSO * .36, 96)
            nota(12, n - 24, p(i / 2), PULSO * .3, 76)
            if i >= 32:
                nota(13, n + 12, p(i / 2), PULSO * .3, 82)
    for b, ns in ((0, (65, 69, 72, 77)), (6.5, (66, 69, 72)), (7, (66, 69, 72)), (11, (67, 70, 74)), (14.5, (64, 67, 70)), (15, (64, 67, 70)), (18, (67, 69, 73)), (22, (68, 71, 74)), (23, (64, 70, 72))):
        for n in ns:
            nota(11, n, p(b), PULSO * .4, 108)
    # batería
    for b in range(24):
        nota(9, 36, p(b), .1, 92 if b % 2 == 0 else 50)
        nota(9, 38, p(b + .5), .08, 62)
        nota(9, 42, p(b), .05, 58)
        nota(9, 42, p(b + .5), .05, 74)
    for t, n, v in ((p(0), 49, 118), (p(8), 55, 84), (p(16), 49, 88), (p(3.5), 76, 100), (p(3.75), 77, 100), (p(11.5), 56, 78), (p(19.5), 76, 100), (p(19.75), 77, 100)):
        nota(9, n, t, .3, v)
    for k in range(6):
        nota(9, 38, p(23) + k * PULSO / 6, .05, 70 + k * 9)
    # golpe final
    f = p(24)
    for c, ns in ((11, (65, 69, 72, 77)), (8, (29, 41)), (6, (89, 101)), (7, (77,)), (13, (101 - 12,)), (10, (53, 65, 69, 72))):
        for n in ns:
            nota(c, n, f, .30, 120)
    for n in (36, 49, 38):
        nota(9, n, f, .3, 120)
    for i in range(primero, len(eventos)):  # todo el arreglo se sube o se baja, menos la batería (canal 9)
        t, orden, d = eventos[i]
        if d[0] >> 4 in (8, 9) and d[0] & 15 != 9:
            eventos[i] = (t, orden, bytes((d[0], d[1] + tono, d[2])))


def midi(ruta):
    vlq = lambda v: bytes([(v >> s & 127) | (128 if s else 0) for s in (21, 14, 7, 0) if v >> s or s == 0])
    pista, antes = b"\x00\xff\x51\x03" + (500000).to_bytes(3, "big"), 0
    for t, _, datos in sorted(eventos, key=lambda e: (round(e[0] * TIC), e[1])):
        k = round(t * TIC)
        pista += vlq(k - antes) + datos
        antes = k
    pista += b"\x00\xff\x2f\x00"
    ruta.write_bytes(b"MThd" + struct.pack(">IHHH", 6, 0, 1, TIC // 2) + b"MTrk" + struct.pack(">I", len(pista)) + pista)


def main():
    (AQUI / "clips").mkdir(exist_ok=True)
    for i, version in enumerate(VERSIONES):
        eventos.clear()
        espacio()
        comedia(*version)
        salida = AQUI / "clips" / ("musica-%d.flac" % i)
        with tempfile.TemporaryDirectory() as d:
            midi(Path(d) / "m.mid")
            subprocess.run(["fluidsynth", "-ni", "-q", "-g", "0.6", "-r", "48000", "-F", str(Path(d) / "m.wav"), BANCO, str(Path(d) / "m.mid")], check=True)
            subprocess.run(["ffmpeg", "-y", "-v", "error", "-i", str(Path(d) / "m.wav"), "-t", str(DURA), "-af",
                            "alimiter=limit=0.9,afade=t=out:st=14.8:d=0.2", "-c:a", "flac", str(salida)], check=True)
        print("listo:", salida.name)


if __name__ == "__main__":
    main()
