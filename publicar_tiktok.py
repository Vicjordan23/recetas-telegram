#!/usr/bin/env python3
"""Publica en TikTok, a traves de la API de Buffer, el video de reels/cola.json que toque (campo "tiktok").

Se publica al momento (shareNow), asi no gasta la cola de 10 del plan gratis. El video se lee de este mismo
repositorio publico. reels/tiktok.json evita repetir (misma logica que publicar_reels.py).
Variables: BUFFER_API_KEY, GITHUB_REPOSITORY, GUARDAR_GIT=1. Con --probar crea un borrador (no publica).
"""
import json
import os
import subprocess
import sys
import urllib.error
import urllib.request

from publicar_reels import AQUI, FORMATO, VIGENCIA, Fallo, ahora_madrid, datetime, escribir, leer

# 24/12, decisión de vic: en este TikTok solo salen los reels 3D de humor. TikTok restringió uno del espacio por «baja
# calidad o no original» y la cuenta estaba a 0 vistas. Los demás siguen en FB, IG, YouTube y Telegram.
# Para volver a publicarlos todos: SOLO = ("",)
SOLO = ("video-",)

MUTACION = """mutation($input: CreatePostInput!) { createPost(input: $input) {
 ... on PostActionSuccess { post { id status } } ... on MutationError { message } } }"""


def pedir(consulta, variables=None):
    cuerpo = json.dumps({"query": consulta, "variables": variables or {}}).encode()
    cabeceras = {"Content-Type": "application/json", "User-Agent": "publicador/1.0",
                 "Authorization": "Bearer " + os.environ["BUFFER_API_KEY"].strip()}
    try:
        with urllib.request.urlopen(urllib.request.Request("https://api.buffer.com", cuerpo, cabeceras), timeout=120) as r:
            datos = json.loads(r.read().decode())
    except urllib.error.HTTPError as e:
        raise Fallo(f"Buffer devolvio {e.code}: {e.read().decode(errors='replace')[:300]}")
    except (OSError, ValueError) as e:
        raise Fallo(f"Sin respuesta valida de Buffer: {e}")
    if datos.get("errors"):
        raise Fallo(f"Buffer: {str(datos['errors'])[:300]}")
    return datos["data"]


def canal_tiktok():
    for org in pedir("{ account { organizations { id } } }")["account"]["organizations"]:
        canales = pedir('{ channels(input: {organizationId: "%s"}) { id name service } }' % org["id"])["channels"]
        for c in canales:
            if c["service"] == "tiktok":
                return c
    raise Fallo("La cuenta de la clave no tiene canal de TikTok")


def crear(canal, entrada, borrador=False):
    url = entrada["video"] if entrada["video"].startswith("http") else \
        f"https://raw.githubusercontent.com/{os.environ['GITHUB_REPOSITORY']}/main/{entrada['video']}"
    datos = {"channelId": canal, "text": entrada["tiktok"], "schedulingType": "automatic", "mode": "shareNow",
             "needsApproval": False, "assets": [{"video": {"url": url}}], "metadata": {"tiktok": {"isAiGenerated": True}}}
    if borrador:
        datos.update(mode="addToQueue", saveToDraft=True)
    r = pedir(MUTACION, {"input": datos})["createPost"]
    if not r.get("post"):
        raise Fallo(f"Buffer rechazo el video: {r.get('message')}")
    return r["post"]["id"]


def guardar(estado):
    escribir(AQUI / "reels" / "tiktok.json", estado)
    if not os.environ.get("GUARDAR_GIT"):
        return
    for orden in (["add", "reels/tiktok.json"], ["commit", "-m", "TikTok: estado de publicacion"],
                  ["pull", "--rebase"], ["push"]):
        subprocess.run(["git", *orden], cwd=str(AQUI), check=True, timeout=60)


def main(args):
    if not os.environ.get("BUFFER_API_KEY"):
        raise Fallo("Falta el secreto BUFFER_API_KEY")
    cola = sorted(leer(AQUI / "reels" / "cola.json", []), key=lambda e: (not e["id"].startswith("dia-"), e["desde"]))
    if args == ["--probar"]:
        for org in pedir("{ account { organizations { id } } }")["account"]["organizations"]:
            for c in pedir('{ channels(input: {organizationId: "%s"}) { id name service } }' % org["id"])["channels"]:
                print(f"::notice::Canal {c['service']}: {c['name']} ({c['id']})")
        for clave, e in leer(AQUI / "carruseles" / "publicados.json", {}).items():
            try:
                p = pedir('{ post(input: {id: "%s"}) { status externalLink error { message } } }' % e.get("id"))["post"]
                print(f"::notice::{clave}: {p}")
            except Fallo as error:
                print(f"::warning::{clave}: {error}")
        canal = canal_tiktok()
        print(f"::notice::Clave correcta. Canal TikTok: {canal['name']}")
        id_ = crear(canal["id"], dict(cola[-1], tiktok=cola[-1].get("tiktok") or "prueba"), borrador=True)
        print("::notice::Borrador de prueba aceptado (video admitido)")
        try:
            pedir('mutation { deletePost(input: {id: "%s"}) { __typename } }' % id_)
            print("::notice::Borrador borrado")
        except Fallo as e:
            print(f"::warning::Borrador sin borrar: {e}")
        return
    estado = leer(AQUI / "reels" / "tiktok.json", {})
    ahora = ahora_madrid()
    for e in cola:
        desde = datetime.strptime(e["desde"], FORMATO)
        if desde.date() != ahora.date():  # 18/12: un reel solo sale el día en que se creó (su precio es de ese día); nada de reintentos al día siguiente
            continue
        if (m := __import__("re").search(r"\d{4}-\d{2}-\d{2}", e["id"])) and m.group(0) != e["desde"][:10]:  # su fecha no es la de salida: el vídeo lleva el precio de otro día
            continue
        if not e["id"].startswith(SOLO):
            continue
        if e.get("tiktok") and e["id"] not in estado and desde <= ahora <= desde + VIGENCIA:
            canal = canal_tiktok()["id"]
            estado[e["id"]] = {"estado": "revisar"}
            guardar(estado)
            try:
                estado[e["id"]] = {"estado": "enviado", "id": crear(canal, e)}
            except Fallo as error:
                if "rechazo" in str(error):  # no se creo nada: reintentar la proxima vez
                    del estado[e["id"]]
                    guardar(estado)
                raise
            guardar(estado)
            print(f"tiktok: enviado {e['id']}")
            return
    print("No hay ningun TikTok que publicar ahora.")


if __name__ == "__main__":
    try:
        main(sys.argv[1:])
    except Fallo as e:
        sys.exit(f"::error::{e}")
