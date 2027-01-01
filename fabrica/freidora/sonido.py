"""Música y efectos propios, sintetizados. python sonido.py salida.wav"""
import numpy as np, sys, wave
SR = 48000; D = 20.0; N = int(SR * D); rg = np.random.default_rng(5); L = np.zeros((N, 2)); M = np.zeros((N, 2))
def pon(b, s, t, v=1., p=0.):
    i = int(t * SR); s = s[:max(0, N - i)]; b[i:i + len(s), 0] += s * v * min(1, 1 - p); b[i:i + len(s), 1] += s * v * min(1, 1 + p)
T = lambda d: np.arange(int(d * SR)) / SR
def filtro(x, f0, f1=None, q=1.2):
    """Paso banda con frecuencia que se mueve (trozos en frecuencia)."""
    n = 2048; h = n // 2; w = np.hanning(n); o = np.zeros(len(x) + n); k = np.fft.rfftfreq(n, 1 / SR) + 1
    for i in range(0, len(x), h):
        s = np.zeros(n); c = x[i:i + n]; s[:len(c)] = c; f = f0 * ((f1 or f0) / f0) ** (i / len(x))
        o[i:i + n] += np.fft.irfft(np.fft.rfft(s * w) * np.exp(-(np.log2(k / f) * q) ** 2))
    return o[:len(x)]
def metal(f, d=.5):
    t = T(d); return sum(a * np.sin(2 * np.pi * f * r * t) * np.exp(-t * k) for r, a, k in ((1, 1, 12), (2.76, .6, 18), (5.4, .35, 28), (8.9, .2, 40)))
def soplo(d, f0, f1, sube=.6):
    t = np.linspace(0, 1, int(d * SR)); e = np.where(t < sube, (t / sube) ** 2, ((1 - t) / (1 - sube)) ** 1.5); return filtro(rg.normal(size=len(t)), f0, f1) * e
def golpe(f=55, d=.5):
    t = T(d); return np.sin(2 * np.pi * (f * t + 4 * (1 - np.exp(-30 * t)))) * np.exp(-9 * t)
# música: 100 pulsos por minuto, cálida y con empuje
P = .6; AC = [(50, 57, 62, 65), (46, 53, 58, 62), (53, 60, 65, 69), (48, 55, 60, 64)]; hz = lambda n: 440 * 2 ** ((n - 69) / 12)
for b in range(34):
    t0 = b * P; ac = AC[(b // 4) % 4]
    if t0 >= D: break
    abierto = 1.2 <= t0 < 16.2
    if abierto or t0 >= 17.4: pon(M, golpe(50, .4), t0, .5)
    if b % 4 == 0:
        t = T(P * 4 + .4); e = np.minimum(1, t / .35) * np.minimum(1, (t[-1] - t) / .4)
        for n in ac:
            for de in (-.12, .1): pon(M, sum(np.sin(2 * np.pi * hz(n + de) * k * t) / k ** 1.9 for k in range(1, 6)) * e, t0, .055, de * 5)
    t = T(.5); pon(M, sum(np.sin(2 * np.pi * hz(ac[0] - 12) * k * t) / k ** 1.5 for k in (1, 2, 3)) * np.exp(-5 * t), t0 + (P / 2 if b % 2 else 0), .22)
    for j in range(4):
        n = ac[(b * 3 + j * (2 if b % 2 else 1)) % 4] + 12 + (12 if (b + j) % 5 == 0 else 0); t = T(.45)
        if abierto or j % 2 == 0: pon(M, (np.sin(2 * np.pi * hz(n) * t) + .3 * np.sin(4 * np.pi * hz(n) * t)) * np.exp(-9 * t), t0 + j * P / 4, .085, (-.5, .3, -.2, .5)[j])
        if abierto: pon(M, filtro(rg.normal(size=int(.05 * SR)), 9000) * np.exp(-T(.05) * 90), t0 + j * P / 4, .10 if j % 2 else .05, .2)
# efectos
for t in np.arange(.2, .6, .028): pon(L, metal(rg.uniform(1500, 3200), .09), t, .09 * (t / .6), rg.uniform(-.5, .5))
pon(L, soplo(1.5, 250, 3200, .25), .55, 1.1); pon(L, golpe(42, .9), .6, .9)
for i in range(22): pon(L, metal(rg.uniform(900, 4200), .45), .7 + 1.5 * (i / 22) ** 1.2, .10, rg.uniform(-.8, .8))
for t, d in ((4.0, 1.6), (6.6, 1.8), (9.2, 1.8), (11.4, 1.6)): pon(L, soplo(d, 300, 900, .5), t, .45, rg.uniform(-.5, .5))
t = T(8.4); pon(L, filtro(rg.normal(size=len(t)), 420, 620, 2) * np.minimum(1, t / 2) * np.minimum(1, (t[-1] - t) / 1.5), 6.0, .16)   # aire de la turbina
for t in (4.0, 5.3, 6.3, 7.3, 8.6, 9.6, 11.2, 12.1): pon(L, metal(1900, .16), t, .10); pon(L, golpe(180, .08), t, .25)
pon(L, soplo(1.7, 3200, 250, .8), 14.5, 1.0)
for i in range(20): pon(L, metal(rg.uniform(800, 3000), .18), 14.7 + 1.5 * (i / 20) ** .8, .11, rg.uniform(-.7, .7))
pon(L, golpe(48, .7), 16.3, 1.0); pon(L, metal(700, .3), 16.3, .22)
pon(L, soplo(1.1, 500, 900, .5), 16.8, .5); pon(L, golpe(90, .2), 17.85, .6)
t = T(3); ch = filtro(rg.normal(size=len(t)), 5200, 4300, 1) * (.4 + .6 * np.clip(filtro(rg.normal(size=len(t)), 30, 30, 1) * 9, 0, 1.5)) * np.minimum(1, t / .4); pon(L, ch, 17.0, .28)
pon(L, metal(1318, 1.8) * .6 + np.sin(2 * np.pi * 1318 * T(1.8)) * np.exp(-3 * T(1.8)), 17.95, .30)
m = M / np.abs(M).max() * .5 + L / np.abs(L).max() * .75; m *= np.minimum(1, (D - np.arange(N) / SR) / .5)[:, None]; m = np.tanh(m * 1.3) * .85
w = wave.open(sys.argv[1], "wb"); w.setnchannels(2); w.setsampwidth(2); w.setframerate(SR); w.writeframes((m * 32767).astype("<i2").tobytes()); w.close()
