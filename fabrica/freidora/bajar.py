"""Baja de Poly Haven (CC0) el entorno y la madera."""
import json, os, urllib.request
W = os.environ.get("FREI_W", "w/")
os.makedirs(W, exist_ok=True)
def u(x):
    return urllib.request.urlopen(urllib.request.Request(x, headers={"User-Agent": "Mozilla/5.0"}), timeout=60).read()
h = json.loads(u("https://api.polyhaven.com/files/brown_photostudio_02"))
open(W + "env.hdr", "wb").write(u(h["hdri"]["2k"]["hdr"]["url"]))
t = json.loads(u("https://api.polyhaven.com/files/dark_wood"))
for k, n in (("Diffuse", "mad.jpg"), ("Rough", "mad_r.jpg"), ("nor_gl", "mad_n.jpg")):
    open(W + n, "wb").write(u(t[k]["2k"]["jpg"]["url"]))
print(os.listdir(W))
