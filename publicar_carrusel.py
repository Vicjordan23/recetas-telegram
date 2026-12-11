#!/usr/bin/env python3
"""Publica por Buffer (shareNow) el carrusel de recetas cuya hora toque.

Lee carruseles/AAAA-MM-DD/textos.json (lo crea carrusel.py). Publica en los canales que tenga conectados la cuenta de
Buffer de recetas (BUFFER_API_KEY): TikTok y, cuando se conecten, Instagram y Facebook (con su Story).
carruseles/publicados.json evita repetir y guarda los errores. Lo lanza publicar.yml cada 30 minutos.
"""
import os
import subprocess

from publicar_reels import AQUI, Fallo, ahora_madrid, escribir, leer
from publicar_tiktok import MUTACION, pedir

HISTORIAS = {"instagram_story": "instagram", "facebook_story": "facebook"}
ESTADO = AQUI / "carruseles" / "publicados.json"


def canales():
    salida = {}
    for org in pedir("{ account { organizations { id } } }")["account"]["organizations"]:
        for c in pedir('{ channels(input: {organizationId: "%s"}) { id name service } }' % org["id"])["channels"]:
            nombre = c["name"].lower()
            # Solo cuentas de recetas: nunca las de Chollesla/Tesla.
            if c["service"] in ("instagram", "facebook", "tiktok") and "tesla" not in nombre and "chollesla" not in nombre:
                salida[c["service"]] = c["id"]
    return salida


def guardar(estado):
    escribir(ESTADO, estado)
    if not os.environ.get("GUARDAR_GIT"):
        return
    for orden in (["add", "carruseles/publicados.json"], ["commit", "-m", "Carrusel: estado de publicacion"],
                  ["pull", "--rebase"], ["push"]):
        subprocess.run(["git", *orden], cwd=str(AQUI), check=True, timeout=60)


def entrada(red, canal, c, fecha):
    base = f"https://raw.githubusercontent.com/{os.environ['GITHUB_REPOSITORY']}/main/carruseles/{fecha}/{c['slug']}"
    comun = {"channelId": canal, "schedulingType": "automatic", "mode": "shareNow", "needsApproval": False}
    if red in HISTORIAS:
        servicio = HISTORIAS[red]
        meta = {"type": "story", "shouldShareToFeed": False} if servicio == "instagram" else {"type": "story"}
        return dict(comun, metadata={servicio: meta}, assets=[{"image": {"url": f"{base}/story.jpg"}}])
    meta = {"instagram": {"type": "post", "shouldShareToFeed": True}, "facebook": {"type": "post"},
            "tiktok": {"title": c["titulo"][:90], "isBrandedContent": True}}[red]
    return dict(comun, text=c["fb" if red == "facebook" else "ig"], metadata={red: meta},
                assets=[{"image": {"url": f"{base}/{i}.jpg"}} for i in range(1, c["paginas"] + 1)])


def main():
    ahora = ahora_madrid()
    fecha, minutos = ahora.strftime("%Y-%m-%d"), ahora.hour * 60 + ahora.minute
    lista = leer(AQUI / "carruseles" / fecha / "textos.json", [])
    if not lista:
        return print("No hay carruseles hoy.")
    if not os.environ.get("BUFFER_API_KEY"):
        raise Fallo("Falta el secreto BUFFER_API_KEY")
    estado = leer(ESTADO, {})
    errores, conectados = [], None
    for c in lista:
        h, m = map(int, c["hora"].split(":"))
        retraso = minutos - (h * 60 + m)
        if not 0 <= retraso < 180:
            continue
        conectados = canales() if conectados is None else conectados
        for red in [*conectados, *[x for x, s in HISTORIAS.items() if s in conectados]]:
            if retraso >= (180 if red in HISTORIAS else 55):
                continue
            clave = f"{fecha}/{c['slug']}/{red}"
            if estado.get(clave, {}).get("estado") in ("enviado", "revisar"):
                continue
            estado[clave] = {"estado": "revisar"}
            guardar(estado)
            try:
                r = pedir(MUTACION, {"input": entrada(red, conectados[HISTORIAS.get(red, red)], c, fecha)})["createPost"]
                if not r.get("post"):
                    raise Fallo(f"Buffer rechazo: {r.get('message')}")
                estado[clave] = {"estado": "enviado", "id": r["post"]["id"]}
                print(f"::notice::{clave} enviado")
            except Fallo as e:
                estado[clave] = {"estado": "error", "motivo": str(e)[:300]}
                errores.append(f"{clave}: {e}")
            guardar(estado)
    if errores:
        raise Fallo("; ".join(errores))


if __name__ == "__main__":
    try:
        main()
    except Fallo as e:
        raise SystemExit(f"::error::{e}")
