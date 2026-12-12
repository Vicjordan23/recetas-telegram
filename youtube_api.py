"""Sube vídeos a YouTube con la API oficial (solo biblioteca estándar).

Secretos FUERA del proyecto (esta carpeta se sincroniza con Drive):
    %USERPROFILE%\\.chollesla\\youtube_cliente.json  (descargado de Google Cloud)
    %USERPROFILE%\\.chollesla\\youtube_token.json    (lo crea «autorizar»)
Este script nunca imprime claves ni tokens.

Uso:
    py youtube_api.py autorizar
    py youtube_api.py subir video.mp4 --titulo "..." --descripcion desc.txt
        [--privacidad private|unlisted|public] [--publicar-en 2026-11-30T17:00:00+01:00]
        [--promocion] [--ia]
Sin --privacidad el vídeo se sube en privado.
"""
import argparse
import base64
import hashlib
import http.server
import json
import os
import secrets
import shutil
import sys
import time
import urllib.error
import urllib.parse
import urllib.request
import webbrowser
from pathlib import Path

CARPETA = Path.home() / ".chollesla"
CLIENTE = CARPETA / "youtube_cliente.json"
TOKEN = CARPETA / "youtube_token.json"
URL_AUTORIZAR = "https://accounts.google.com/o/oauth2/v2/auth"
URL_TOKEN = "https://oauth2.googleapis.com/token"
URL_API = "https://www.googleapis.com/youtube/v3"
URL_SUBIDA = "https://www.googleapis.com/upload/youtube/v3/videos"
PERMISOS = (
    "https://www.googleapis.com/auth/youtube.upload "
    "https://www.googleapis.com/auth/youtube.readonly"
)
ESPERA_AUTORIZACION = 600


def salir(mensaje):
    sys.exit("ERROR: " + mensaje)


def pedir(url, datos=None, cabeceras=None, metodo=None, espera=60):
    peticion = urllib.request.Request(url, data=datos, headers=cabeceras or {}, method=metodo)
    try:
        with urllib.request.urlopen(peticion, timeout=espera) as respuesta:
            return dict(respuesta.headers), respuesta.read()
    except urllib.error.HTTPError as error:
        cuerpo = error.read().decode("utf-8", "replace")[:600]
        salir(f"Google respondió {error.code}: {cuerpo}")
    except urllib.error.URLError as error:
        salir(f"sin conexión con Google: {error.reason}")


def guardar_cliente():
    """Copia el JSON recién descargado a la carpeta privada si aún no está."""
    if CLIENTE.exists():
        return
    descargas = Path.home() / "Downloads"
    candidatos = sorted(descargas.glob("client_secret*.json"), key=os.path.getmtime)
    if not candidatos:
        salir(f"no encuentro client_secret*.json en {descargas} ni {CLIENTE}")
    CARPETA.mkdir(exist_ok=True)
    shutil.copyfile(candidatos[-1], CLIENTE)
    print(f"Cliente copiado a {CLIENTE}. El original sigue en Descargas.")


def leer_cliente():
    guardar_cliente()
    datos = json.loads(CLIENTE.read_text(encoding="utf-8"))
    if "installed" not in datos:
        salir("el cliente no es de tipo «App de escritorio»")
    return datos["installed"]


def autorizar():
    cliente = leer_cliente()
    verificador = secrets.token_urlsafe(64)
    reto = base64.urlsafe_b64encode(hashlib.sha256(verificador.encode()).digest()).rstrip(b"=")
    estado = secrets.token_urlsafe(24)
    recibido = {}

    class Vuelta(http.server.BaseHTTPRequestHandler):
        def do_GET(self):
            consulta = dict(urllib.parse.parse_qsl(urllib.parse.urlsplit(self.path).query))
            if consulta.get("state") != estado:
                self.send_error(404)
                return
            recibido.update(consulta)
            self.send_response(200)
            self.send_header("Content-Type", "text/html; charset=utf-8")
            self.end_headers()
            self.wfile.write("<h1>Listo. Puedes cerrar esta pestaña.</h1>".encode("utf-8"))

        def log_message(self, *args):
            pass  # el código de autorización no debe quedar en la consola

    servidor = http.server.HTTPServer(("127.0.0.1", 0), Vuelta)
    servidor.timeout = 5
    vuelta = f"http://127.0.0.1:{servidor.server_port}"
    url = URL_AUTORIZAR + "?" + urllib.parse.urlencode({
        "client_id": cliente["client_id"],
        "redirect_uri": vuelta,
        "response_type": "code",
        "scope": PERMISOS,
        "access_type": "offline",
        "prompt": "consent select_account",
        "state": estado,
        "code_challenge": reto.decode(),
        "code_challenge_method": "S256",
    })
    print("Abriendo Google. Elige el canal de Chollesla y acepta los permisos.")
    print("Si no se abre solo, abre esta dirección:\n" + url, flush=True)
    webbrowser.open(url)
    limite = time.time() + ESPERA_AUTORIZACION
    while not recibido and time.time() < limite:
        servidor.handle_request()
    servidor.server_close()
    if "code" not in recibido:
        salir("autorización no completada: " + recibido.get("error", "tiempo agotado"))
    _, cuerpo = pedir(URL_TOKEN, urllib.parse.urlencode({
        "client_id": cliente["client_id"],
        "client_secret": cliente["client_secret"],
        "code": recibido["code"],
        "code_verifier": verificador,
        "redirect_uri": vuelta,
        "grant_type": "authorization_code",
    }).encode())
    respuesta = json.loads(cuerpo)
    if "refresh_token" not in respuesta:
        salir("Google no devolvió token de refresco")
    CARPETA.mkdir(exist_ok=True)
    TOKEN.write_text(json.dumps({"refresh_token": respuesta["refresh_token"]}), encoding="utf-8")
    print(f"Autorización guardada en {TOKEN}")
    print("Canal autorizado: " + canal(respuesta["access_token"]))


def canal(acceso):
    _, cuerpo = pedir(f"{URL_API}/channels?part=snippet&mine=true",
                      cabeceras={"Authorization": f"Bearer {acceso}"})
    elementos = json.loads(cuerpo).get("items", [])
    return elementos[0]["snippet"]["title"] if elementos else "(la cuenta no tiene canal)"


def token_acceso():
    if not TOKEN.exists():
        salir("primero ejecuta: py youtube_api.py autorizar")
    cliente = leer_cliente()
    _, cuerpo = pedir(URL_TOKEN, urllib.parse.urlencode({
        "client_id": cliente["client_id"],
        "client_secret": cliente["client_secret"],
        "refresh_token": json.loads(TOKEN.read_text(encoding="utf-8"))["refresh_token"],
        "grant_type": "refresh_token",
    }).encode())
    return json.loads(cuerpo)["access_token"]


def metadatos(args):
    descripcion = Path(args.descripcion).read_text(encoding="utf-8") if args.descripcion else ""
    if not args.titulo.strip() or len(args.titulo) > 100:
        salir("el título debe tener entre 1 y 100 caracteres")
    estado = {"privacyStatus": args.privacidad, "selfDeclaredMadeForKids": False,
              "containsSyntheticMedia": args.ia}
    if args.publicar_en:
        if args.privacidad != "private":
            salir("--publicar-en exige privacidad private (YouTube lo hace público a esa hora)")
        estado["publishAt"] = args.publicar_en
    datos = {"snippet": {"title": args.titulo, "description": descripcion, "categoryId": "2"},
             "status": estado}
    if args.promocion:
        datos["paidProductPlacementDetails"] = {"hasPaidProductPlacement": True}
    return datos


def subir(args):
    video = Path(args.video)
    if not video.is_file():
        salir(f"no existe {video}")
    datos = metadatos(args)
    contenido = video.read_bytes()
    acceso = token_acceso()
    cabeceras, _ = pedir(
        f"{URL_SUBIDA}?uploadType=resumable&part={','.join(datos)}",
        json.dumps(datos).encode("utf-8"),
        {"Authorization": f"Bearer {acceso}", "Content-Type": "application/json; charset=utf-8",
         "X-Upload-Content-Type": "video/mp4", "X-Upload-Content-Length": str(len(contenido))},
    )
    destino = {k.lower(): v for k, v in cabeceras.items()}.get("location")
    if not destino:
        salir("YouTube no devolvió la dirección de subida")
    _, cuerpo = pedir(destino, contenido,
                      {"Authorization": f"Bearer {acceso}", "Content-Type": "video/mp4"},
                      metodo="PUT", espera=900)
    resultado = json.loads(cuerpo)
    print(f"Subido: https://youtube.com/shorts/{resultado['id']} "
          f"(privacidad: {resultado['status']['privacyStatus']})")


def main():
    parser = argparse.ArgumentParser(description="Subida a YouTube por API")
    ordenes = parser.add_subparsers(dest="orden", required=True)
    ordenes.add_parser("autorizar")
    orden = ordenes.add_parser("subir")
    orden.add_argument("video")
    orden.add_argument("--titulo", required=True)
    orden.add_argument("--descripcion", help="archivo de texto UTF-8")
    orden.add_argument("--privacidad", default="private", choices=["private", "unlisted", "public"])
    orden.add_argument("--publicar-en", help="fecha ISO 8601 con zona horaria")
    orden.add_argument("--promocion", action="store_true", help="declara contenido promocional pagado")
    orden.add_argument("--ia", action="store_true", help="declara contenido sintético realista")
    args = parser.parse_args()
    autorizar() if args.orden == "autorizar" else subir(args)


if __name__ == "__main__":
    main()
