"""Lectura puntual (no se fusiona): vistas de cada reel de la página de Facebook y de su Instagram. Solo peticiones GET."""
import json, os, urllib.parse, urllib.request, urllib.error
from concurrent.futures import ThreadPoolExecutor
T = os.environ["FB_PAGE_TOKEN"]; A = "https://graph.facebook.com/v21.0/"
def g(url):
    try:
        return json.load(urllib.request.urlopen(url, timeout=40))
    except urllib.error.HTTPError as e:
        try: return {"error": json.load(e)["error"].get("message", "")[:150]}
        except Exception: return {"error": str(e.code)}
def u(r, **p): return A + r + "?" + urllib.parse.urlencode({**p, "access_token": T})
def todas(url):
    out = []
    while url and len(out) < 600:
        d = g(url)
        if "error" in d: print("ERR", d["error"]); break
        out += d.get("data", []); url = d.get("paging", {}).get("next")
    return out
def v(i, m, r):
    d = g(u(f"{i}/{r}", metric=m))
    return {x["name"]: x["values"][0]["value"] for x in d.get("data", []) if x.get("values")} or d.get("error")
me = g(u("me", fields="id,name,instagram_business_account"))
fb = todas(u(f"{me['id']}/video_reels", fields="id,created_time,description,length", limit=50))
ig = todas(u(f"{me['instagram_business_account']['id']}/media", fields="id,timestamp,caption,media_product_type,permalink,like_count", limit=50)) if me.get("instagram_business_account") else []
ig = [x for x in ig if x.get("media_product_type") == "REELS"]
with ThreadPoolExecutor(6) as ex:
    a = list(ex.map(lambda x: v(x["id"], "fb_reels_total_plays,total_video_views", "video_insights"), fb))
    b = list(ex.map(lambda x: v(x["id"], "views,shares,saved,reach", "insights"), ig))
for x, y in zip(fb, a): print("FILA", json.dumps(["fb", x["id"], x["created_time"][:16], y, (x.get("description") or "")[:140]], ensure_ascii=False))
for x, y in zip(ig, b): print("FILA", json.dumps(["ig", x["id"], x["timestamp"][:16], y, (x.get("caption") or "")[:140], x.get("permalink")], ensure_ascii=False))
print("FIN", me.get("name"), len(fb), len(ig))
