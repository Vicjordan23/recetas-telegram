import json, re, sys, urllib.request
from concurrent.futures import ThreadPoolExecutor
sys.path.insert(0, ".")
sys.stdout.reconfigure(encoding="utf-8")
from mensajes import cargar
revs = [m for m in cargar() if m["tipo"].upper().startswith("REVIEW")]
urls = sorted({m["url"] for m in revs})
print("mensajes review:", len(revs), "urls unicas:", len(urls))
RX = re.compile(r"amazon\.es/dp/([A-Z0-9]{10})")
def f(u):
    try:
        req = urllib.request.Request(u + "?mapa=1", headers={"User-Agent": "Mozilla/5.0"})
        h = urllib.request.urlopen(req, timeout=30).read().decode("utf-8", "ignore")
        m = RX.search(h)
        return u, (m.group(1) if m else None)
    except Exception as e:
        return u, None
with ThreadPoolExecutor(8) as ex:
    res = list(ex.map(f, urls))
mapa = {u: a for u, a in res if a}
print("con ASIN:", len(mapa), "sin ASIN:", len(urls) - len(mapa))
json.dump(mapa, open("asin_map.json", "w", encoding="utf-8"), indent=0, ensure_ascii=False)
