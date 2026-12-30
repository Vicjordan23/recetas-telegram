"""Cifras de YouTube, X y Pinterest para la página central (chollesla.es/central › «Redes sociales»).

Archivo idéntico en los cuatro repositorios; lo lanza metricas.yml dos veces al día. Escribe reels/metricas_redes.json.
Solo cifras públicas de la marca. Si una red falla, deja lo último leído y apunta el fallo (sin claves).

- YouTube: API oficial, con YOUTUBE_CLIENTE y YOUTUBE_TOKEN (los de subir vídeos ya tienen permiso de lectura).
- X: la dirección de cada mensaje la da Buffer (BUFFER_API_KEY); vistas y seguidores, api.fxtwitter.com, un servicio
  público NO oficial (la API de X es de pago). Hace falta al menos un mensaje publicado en los últimos 30 días.
- Pinterest: el dato público que Pinterest da para sus botones, con PINTEREST_USUARIO.

Una red sin su variable no se mira. Uso: python metricas_redes.py [--sin-guardar]
"""
import json
import os
import re
import sys
import urllib.error
import urllib.parse
import urllib.request
from datetime import datetime, timedelta, timezone
from pathlib import Path

RAIZ = Path(__file__).resolve().parent
SALIDA = RAIZ / "reels" / "metricas_redes.json"
ENVIADOS = RAIZ / "reels" / "redes_buffer.json"
DIAS = 7
YT = "https://www.googleapis.com/youtube/v3/"


def pedir(url, datos=None, cabeceras=None):
    p = urllib.request.Request(url, data=datos, headers={"User-Agent": "Mozilla/5.0", **(cabeceras or {})})
    try:
        with urllib.request.urlopen(p, timeout=30) as r:
            return json.load(r)
    except urllib.error.HTTPError as e:
        raise RuntimeError(f"{urllib.parse.urlsplit(url).netloc} respondió {e.code}") from None
    except (OSError, ValueError) as e:
        raise RuntimeError(f"{urllib.parse.urlsplit(url).netloc}: {type(e).__name__}") from None


def entero(v):
    return int(v) if v is not None else None


def iso(f):
    return f.strftime("%Y-%m-%dT%H:%M:%SZ")


def youtube(ahora):
    cliente = json.loads(os.environ["YOUTUBE_CLIENTE"])["installed"]
    acceso = pedir("https://oauth2.googleapis.com/token", urllib.parse.urlencode({
        "client_id": cliente["client_id"], "client_secret": cliente["client_secret"],
        "refresh_token": json.loads(os.environ["YOUTUBE_TOKEN"])["refresh_token"], "grant_type": "refresh_token"}).encode())["access_token"]
    api = lambda ruta, **p: pedir(f"{YT}{ruta}?{urllib.parse.urlencode(p)}", cabeceras={"Authorization": f"Bearer {acceso}"})
    c = api("channels", part="snippet,statistics,contentDetails", mine="true")["items"][0]
    est = c["statistics"]
    d = {"usuario": c["snippet"].get("customUrl", "").lstrip("@"), "seguidores": entero(est.get("subscriberCount")),
         "publicaciones": entero(est.get("videoCount")), "vistas_total": entero(est.get("viewCount")),
         "recientes": 0, "vistas": 0, "me_gusta": 0, "ultimo": None}
    if not d["publicaciones"]:
        return d
    lista = api("playlistItems", part="contentDetails", playlistId=c["contentDetails"]["relatedPlaylists"]["uploads"], maxResults=50)["items"]
    videos = api("videos", part="snippet,statistics", id=",".join(v["contentDetails"]["videoId"] for v in lista))["items"]
    d["ultimo"] = max((v["snippet"]["publishedAt"] for v in videos), default=None)
    ultimos = [v["statistics"] for v in videos if v["snippet"]["publishedAt"] >= iso(ahora - timedelta(days=DIAS))]
    return {**d, "recientes": len(ultimos), "vistas": sum(int(s.get("viewCount", 0)) for s in ultimos),
            "me_gusta": sum(int(s.get("likeCount", 0)) for s in ultimos)}


def mensajes_x(enviados, ahora):
    """Los de los últimos DIAS días y, si no hay ninguno, el último de 30 días (sirve para leer los seguidores)."""
    filas = sorted(((f["fecha"], f["id"]) for f in enviados.get("twitter", {}).values() if f.get("estado") == "enviado" and f.get("id")), reverse=True)
    dia = lambda n: (ahora - timedelta(days=n)).strftime("%Y-%m-%d")
    return [i for f, i in filas if f > dia(DIAS)][:20] or [i for f, i in filas if f > dia(30)][:1]


def x(ahora):
    enviados = json.loads(ENVIADOS.read_text(encoding="utf-8")) if ENVIADOS.exists() else {}
    leidos, fallo = [], "aún no hay ningún mensaje publicado"
    for i in mensajes_x(enviados, ahora):
        try:
            r = pedir("https://api.buffer.com", json.dumps({"query": '{ post(input: {id: "%s"}) { externalLink } }' % i}).encode(),
                      {"Content-Type": "application/json", "Authorization": "Bearer " + os.environ["BUFFER_API_KEY"].strip()})
            enlace = ((r.get("data") or {}).get("post") or {}).get("externalLink") or ""
            m = re.search(r"(?:x|twitter)\.com/(\w+)/status/(\d+)", enlace)
            if not m:
                raise RuntimeError("Buffer no da la dirección del mensaje")
            leidos.append(pedir(f"https://api.fxtwitter.com/{m[1]}/status/{m[2]}")["tweet"])
        except (RuntimeError, KeyError) as e:
            fallo = str(e)
    if not leidos:
        raise RuntimeError(fallo)
    autor = max(leidos, key=lambda t: t["created_timestamp"])["author"]
    ultimos = [t for t in leidos if t["created_timestamp"] >= (ahora - timedelta(days=DIAS)).timestamp()]
    return {"usuario": autor["screen_name"], "seguidores": autor.get("followers"), "recientes": len(ultimos),
            "vistas": sum(t.get("views") or 0 for t in ultimos), "me_gusta": sum(t.get("likes") or 0 for t in ultimos),
            "ultimo": iso(datetime.fromtimestamp(max(t["created_timestamp"] for t in leidos), timezone.utc))}


def pinterest(_ahora):
    usuario = os.environ["PINTEREST_USUARIO"]
    d = pedir(f"https://widgets.pinterest.com/v3/pidgets/users/{urllib.parse.quote(usuario)}/pins/")["data"]
    return {"usuario": usuario, "seguidores": d["user"].get("follower_count"), "publicaciones": d["user"].get("pin_count"),
            "leidos": len(d["pins"]), "guardados": sum(p.get("repin_count") or 0 for p in d["pins"])}


REDES = {"youtube": (youtube, "YOUTUBE_TOKEN"), "x": (x, "BUFFER_API_KEY"), "pinterest": (pinterest, "PINTEREST_USUARIO")}


def medir(anterior, ahora):
    datos = {"generado": iso(ahora), "dias": DIAS}
    for red, (leer, variable) in REDES.items():
        if not os.environ.get(variable, "").strip():
            datos[red] = None
            continue
        try:
            datos[red] = {**leer(ahora), "leido": iso(ahora), "error": None}
        except (RuntimeError, KeyError, IndexError, TypeError, ValueError) as e:
            detalle = str(e) if isinstance(e, RuntimeError) else f"respuesta inesperada ({type(e).__name__})"
            datos[red] = {**(anterior.get(red) or {}), "error": detalle[:200]}
    return datos


def main():
    anterior = json.loads(SALIDA.read_text(encoding="utf-8")) if SALIDA.exists() else {}
    texto = json.dumps(medir(anterior, datetime.now(timezone.utc)), ensure_ascii=False, indent=1)
    print(texto)
    if "--sin-guardar" not in sys.argv:
        SALIDA.write_text(texto + "\n", encoding="utf-8")


if __name__ == "__main__":
    main()
