"""Cifras de Facebook e Instagram para el panel principal (chollesla.es/admin › «Todas las webs»).

Usa el mismo FB_PAGE_TOKEN con el que se publican los reels: no hace falta ningún token nuevo.
Escribe reels/metricas.json con seguidores de la página y de la cuenta de Instagram y con las
vistas de los reels publicados en los últimos 7 días (ids de reels/publicados.json).
Solo cifras públicas de la marca: ningún dato de personas. Si Meta falla, se guarda el error
(sin el token) para que el panel avise de que el token está caído.

Uso: FB_PAGE_TOKEN=... python metricas_meta.py [--sin-guardar]
"""
import json
import os
import sys
import urllib.error
import urllib.parse
import urllib.request
from datetime import datetime, timedelta, timezone
from pathlib import Path

API = "https://graph.facebook.com/v21.0"
RAIZ = Path(__file__).resolve().parent
PUBLICADOS = RAIZ / "reels" / "publicados.json"
SALIDA = RAIZ / "reels" / "metricas.json"
DIAS = 7
MAXIMO = 60  # reels por red como mucho, para no gastar llamadas


def llamar(ruta: str, token: str, **parametros) -> dict:
    parametros["access_token"] = token
    url = f"{API}/{ruta}?{urllib.parse.urlencode(parametros)}"
    try:
        with urllib.request.urlopen(url, timeout=30) as r:
            return json.load(r)
    except urllib.error.HTTPError as e:
        try:
            err = json.load(e).get("error", {})
        except Exception:  # noqa: BLE001
            err = {}
        raise RuntimeError(f"Meta {err.get('code', e.code)}: {err.get('message', 'error')}"[:300]) from None


def fecha_utc(texto: str):
    try:
        return datetime.strptime(texto[:16], "%Y-%m-%d %H:%M").replace(tzinfo=timezone.utc)
    except (TypeError, ValueError):
        return None


def recientes(publicados: dict, red: str, ahora: datetime) -> list[str]:
    """Ids de los reels publicados en esa red en los últimos DIAS días, del más nuevo al más viejo."""
    filas = []
    for porred in publicados.values():
        v = (porred or {}).get(red) or {}
        f = fecha_utc(v.get("fecha", ""))
        if v.get("estado") == "publicado" and v.get("id") and f and f >= ahora - timedelta(days=DIAS):
            filas.append((f, str(v["id"])))
    return [i for _, i in sorted(filas, reverse=True)[:MAXIMO]]


def valor(insights: dict, *nombres: str):
    for d in insights.get("data", []):
        if d.get("name") in nombres:
            vals = d.get("values") or [{}]
            v = vals[0].get("value")
            if isinstance(v, (int, float)):
                return int(v)
    return None


AVISOS: dict[str, str] = {}


def vistas_facebook(ids: list[str], token: str) -> tuple[int, int]:
    total, leidos = 0, 0
    for i in ids:
        try:
            r = llamar(f"{i}/video_insights", token, metric="fb_reels_total_plays,total_video_views")
            n = valor(r, "fb_reels_total_plays", "total_video_views")
            if n is None:
                AVISOS.setdefault("facebook", "sin dato: " + json.dumps(r)[:200])
        except RuntimeError as e:
            AVISOS.setdefault("facebook", str(e))
            n = None
        if n is not None:
            total, leidos = total + n, leidos + 1
    return total, leidos


def vistas_instagram(ids: list[str], token: str) -> tuple[int, int]:
    total, leidos = 0, 0
    for i in ids:
        n = None
        for metrica in ("views", "plays"):
            try:
                r = llamar(f"{i}/insights", token, metric=metrica)
                n = valor(r, metrica)
                if n is None:
                    AVISOS.setdefault("instagram", "sin dato: " + json.dumps(r)[:200])
                break
            except RuntimeError as e:
                AVISOS.setdefault("instagram", str(e))
                continue
        if n is not None:
            total, leidos = total + n, leidos + 1
    return total, leidos


def medir(token: str, publicados: dict, ahora: datetime) -> dict:
    datos: dict = {"generado": ahora.strftime("%Y-%m-%dT%H:%M:%SZ"), "dias": DIAS, "facebook": None, "instagram": None, "error": None}
    try:
        p = llamar("me", token, fields="name,followers_count,fan_count,instagram_business_account{username,followers_count,media_count}")
    except RuntimeError as e:
        datos["error"] = str(e)
        return datos
    ids_fb = recientes(publicados, "facebook", ahora)
    vistas, leidos = vistas_facebook(ids_fb, token)
    datos["facebook"] = {"pagina": p.get("name"), "seguidores": p.get("followers_count"), "me_gusta": p.get("fan_count"), "reels": len(ids_fb), "reels_leidos": leidos, "vistas": vistas}
    ig = p.get("instagram_business_account") or {}
    if ig.get("id"):
        ids_ig = recientes(publicados, "instagram", ahora)
        vistas, leidos = vistas_instagram(ids_ig, token)
        datos["instagram"] = {"usuario": ig.get("username"), "seguidores": ig.get("followers_count"), "publicaciones": ig.get("media_count"), "reels": len(ids_ig), "reels_leidos": leidos, "vistas": vistas}
    datos["avisos"] = AVISOS or None
    return datos


def main() -> int:
    token = os.environ.get("FB_PAGE_TOKEN", "").strip()
    publicados = json.loads(PUBLICADOS.read_text(encoding="utf-8")) if PUBLICADOS.exists() else {}
    ahora = datetime.now(timezone.utc)
    datos = medir(token, publicados, ahora) if token else {"generado": ahora.strftime("%Y-%m-%dT%H:%M:%SZ"), "dias": DIAS, "facebook": None, "instagram": None, "error": "Falta el secreto FB_PAGE_TOKEN"}
    texto = json.dumps(datos, ensure_ascii=False, indent=1)
    print(texto)
    if "--sin-guardar" not in sys.argv:
        SALIDA.write_text(texto + "\n", encoding="utf-8")
    return 0


if __name__ == "__main__":
    sys.exit(main())
