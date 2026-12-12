"""Base electrónica propia (sintetizada, sin derechos de terceros) y mezcla en un vídeo.
Uso: py musica_propia.py videos/<nombre>.mp4   ->  videos/<nombre>_musica.mp4
"""
import array
import math
import random
import subprocess
import sys
import tempfile
import wave
from pathlib import Path

import imageio_ffmpeg

SR = 44100
PULSO = 60 / 112  # 112 pulsos por minuto
ACORDES = [(57, 60, 64), (53, 57, 60), (48, 52, 55), (55, 59, 62)]  # Am F C G


def hz(nota):
    return 440 * 2 ** ((nota - 69) / 12)


def sumar(mezcla, inicio, dur, onda, vol):
    i0 = int(inicio * SR)
    for i in range(int(dur * SR)):
        if i0 + i >= len(mezcla):
            break
        mezcla[i0 + i] += vol * onda(i / SR)


def componer(segundos):
    azar = random.Random(2026)
    m = [0.0] * int(segundos * SR)
    pulsos = int(segundos / PULSO) + 1
    for p in range(pulsos):
        t = p * PULSO
        acorde = ACORDES[(p // 4) % len(ACORDES)]
        # Bombo
        sumar(m, t, 0.28, lambda x: math.sin(2 * math.pi * (48 * x + 4.5 * (1 - math.exp(-28 * x)))) * math.exp(-13 * x), 0.55)
        # Palmada en los pulsos pares
        if p % 2 == 1:
            sumar(m, t, 0.14, lambda x: azar.uniform(-1, 1) * math.exp(-34 * x), 0.16)
        # Charles a contratiempo
        sumar(m, t + PULSO / 2, 0.05, lambda x: azar.uniform(-1, 1) * math.exp(-90 * x), 0.09)
        # Bajo en corcheas
        for k in (0.5, 0.75):
            f = hz(acorde[0] - 12)
            sumar(m, t + k * PULSO, PULSO * 0.22,
                  lambda x, f=f: (math.sin(2 * math.pi * f * x) + 0.35 * math.sin(4 * math.pi * f * x)) * math.exp(-7 * x) * min(1, x * 200), 0.26)
        # Colchón del acorde al empezar cada compás
        if p % 4 == 0:
            largo = PULSO * 4
            for n in acorde:
                f = hz(n)
                sumar(m, t, largo,
                      lambda x, f=f, d=largo: (math.sin(2 * math.pi * f * x) + math.sin(2 * math.pi * f * 1.004 * x)) * min(1, x * 6, (d - x) * 6), 0.035)
        # Arpegio
        for s in range(4):
            f = hz(acorde[s % 3] + 12)
            sumar(m, t + s * PULSO / 4, 0.16,
                  lambda x, f=f: math.sin(2 * math.pi * f * x) * math.exp(-18 * x) * min(1, x * 300), 0.09)
    pico = max(abs(v) for v in m) or 1
    n = len(m)
    return array.array("h", (int(v / pico * 0.82 * 32767 * min(1, (n - i) / (SR * 1.2))) for i, v in enumerate(m)))


def main(video):
    video = Path(video)
    ff = imageio_ffmpeg.get_ffmpeg_exe()
    info = subprocess.run([ff, "-i", str(video)], capture_output=True, text=True, errors="replace").stderr
    h, mi, s = info.split("Duration: ")[1].split(",")[0].split(":")
    segundos = int(h) * 3600 + int(mi) * 60 + float(s)
    salida = video.with_name(video.stem + "_musica.mp4")
    with tempfile.TemporaryDirectory() as tmp:
        pista = Path(tmp) / "base.wav"
        with wave.open(str(pista), "wb") as w:
            w.setnchannels(1)
            w.setsampwidth(2)
            w.setframerate(SR)
            w.writeframes(componer(segundos).tobytes())
        subprocess.run([ff, "-y", "-loglevel", "error", "-i", str(video), "-i", str(pista), "-map", "0:v", "-map", "1:a",
                        "-c:v", "copy", "-c:a", "aac", "-b:a", "192k", "-ac", "2", "-shortest", "-movflags", "+faststart",
                        str(salida)], check=True)
    print("OK", salida, round(segundos, 2), "s", salida.stat().st_size // 1024, "KB")


if __name__ == "__main__":
    main(sys.argv[1])
