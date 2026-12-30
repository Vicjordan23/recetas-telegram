#!/usr/bin/env python3
"""Publica por Buffer, en Threads y en X, los reels «video-…» de hoy cuando ya han salido en Facebook.

Uno por red en cada ejecución (lo lanza publicar.yml cada 30 minutos). reels/redes_buffer.json evita repetir: se marca
«revisar» y se guarda ANTES de enviar; lo que quede así no se reintenta solo. Si la cuenta de Buffer aún no tiene
la red conectada, no hace nada y vuelve a mirar al día siguiente: empieza sola al conectarla.
Idéntico en tesla-telegram y recetas-telegram; el de chollovoltio y chollobrico es el mismo sin X (30/12/2026).

Variables: BUFFER_API_KEY, BUFFER_MARCA (trozo del nombre de la cuenta: nunca se publica en otra),
BUFFER_REDES («threads», «twitter» = X; el plan gratis de Buffer rechaza YouTube, 29/12/2026: va por youtube_diario.py), THREADS_TEMA, GITHUB_REPOSITORY, GUARDAR_GIT=1.
Uso: python3 publicar_redes_buffer.py [--prueba]   (--prueba enseña lo que tocaría, sin enviar ni consultar Buffer)
"""
import os
import re
import subprocess
import sys
import time

from publicar_reels import AQUI, Fallo, ahora_madrid, escribir, leer
from publicar_tiktok import MUTACION, pedir

ESTADO = AQUI / "reels" / "redes_buffer.json"
INTENTOS = 3


def titulo(entrada):
    """La primera línea del texto de Instagram; YouTube admite 100 letras y no admite < ni >."""
    texto = re.sub("[<>]", "", entrada["instagram"].split("\n")[0]).strip()
    return (texto if len(texto) <= 91 else texto[:90].rsplit(" ", 1)[0] + "…") + " #Shorts"


def largo_x(texto):
    """Lo que cuenta X: cada enlace, 23; cada emoji, 2 (aquí, de más antes que de menos)."""
    return sum(1 if ord(c) < 0x1100 or 0x2000 <= ord(c) <= 0x201F else 2 for c in re.sub(r"https?://\S+", "x" * 23, texto))


def texto_x(entrada):
    """El gancho, lo que quepa del texto y el enlace a la web, en 280 letras; sin hashtags."""
    texto = entrada["facebook"].replace("utm_source=facebook", "utm_source=x")
    enlace = next((u for u in re.findall(r"https?://\S+", texto) if "t.me/" not in u), "")
    final = (f"👉 {enlace}\n" if enlace else "") + "Vídeo creado con IA."
    parrafos = [p.strip() for p in re.sub(r"(?m)^\s*#.*$", "", texto).split("\n\n")
                if p.strip() and "http" not in p and " IA" not in p and not p.startswith("Mándaselo")]
    cabe = lambda ps: largo_x("\n\n".join(ps + [final])) <= 280
    while len(parrafos) > 1 and not cabe(parrafos):
        parrafos.pop()
    while parrafos and not cabe(parrafos):
        parrafos[0] = parrafos[0].rstrip("…").rsplit(" ", 1)[0] + "…" if " " in parrafos[0] else ""
        parrafos = [p for p in parrafos if p]
    return "\n\n".join(parrafos + [final])


def texto_para(red, entrada):
    """El texto de Facebook con las visitas apuntadas a esta red. En Threads, sin hashtags y con 500 letras como mucho."""
    if red == "twitter":
        return texto_x(entrada)
    texto = entrada["facebook"].replace("utm_source=facebook", "utm_source=" + red).strip()
    if red != "threads":
        return re.sub("[<>]", "", texto)
    parrafos = [p for p in re.sub(r"(?m)^\s*#.*$", "", texto).strip().split("\n\n") if p.strip()]
    while len("\n\n".join(parrafos)) > 500 and len(parrafos) > 1:
        # se quita el último párrafo que no lleve enlace ni avise de la IA
        sobra = [i for i, p in enumerate(parrafos) if i and "http" not in p and "IA" not in p]
        parrafos.pop(sobra[-1] if sobra else -1)
    corto = "\n\n".join(parrafos).strip()
    return corto if len(corto) <= 500 else corto[:499].rsplit(" ", 1)[0] + "…"


def toca(cola, publicados, hechos, hoy):
    """-> la primera entrada de hoy que ya salió en Facebook y falta en esta red, o None."""
    for e in cola:
        previo = hechos.get(e["id"], {})
        if (e["id"].startswith("video-") and e["desde"][:10] == hoy and e.get("facebook") and e.get("instagram")
                and publicados.get(e["id"], {}).get("facebook", {}).get("estado") == "publicado"
                and previo.get("estado", "rechazado") == "rechazado" and previo.get("intentos", 0) < INTENTOS):
            return e
    return None


def elegir(canales, red, marca):
    """El canal de esa red cuyo nombre lleva la marca, o None."""
    limpio = lambda t: re.sub(r"[^a-z0-9]", "", (t or "").lower())
    for c in canales:
        if c["service"] == red and marca and limpio(marca) in limpio(c["name"]):
            return c
    return None


def canales():
    return [c for org in pedir("{ account { organizations { id } } }")["account"]["organizations"]
            for c in pedir('{ channels(input: {organizationId: "%s"}) { id name service } }' % org["id"])["channels"]]


def datos(red, canal, entrada):
    url = entrada["video"] if entrada["video"].startswith("http") else \
        f"https://raw.githubusercontent.com/{os.environ['GITHUB_REPOSITORY']}/main/{entrada['video']}"
    if red == "youtube":
        extra = {"type": "short", "title": titulo(entrada), "categoryId": "24", "privacy": "public",
                 "madeForKids": False, "isAiGenerated": True}
    elif red == "twitter":
        extra = {"isAiGenerated": True}
    else:
        extra = {"type": "post"}
        if os.environ.get("THREADS_TEMA"):
            extra["topic"] = os.environ["THREADS_TEMA"]
    return {"channelId": canal, "text": texto_para(red, entrada), "schedulingType": "automatic", "mode": "shareNow",
            "needsApproval": False, "assets": [{"video": {"url": url}}], "metadata": {red: extra}}


def guardar(estado):
    escribir(ESTADO, estado)
    if not os.environ.get("GUARDAR_GIT"):
        return
    git = lambda *a: subprocess.run(["git", *a], cwd=str(AQUI), check=True, timeout=60)
    git("add", str(ESTADO))
    if subprocess.run(["git", "diff", "--cached", "--quiet"], cwd=str(AQUI)).returncode:
        git("commit", "-qm", "Threads y X: estado de publicacion")
    for intento in range(4):  # otro trabajo puede subir a main en el mismo instante
        git("pull", "--rebase", "--autostash", "-q")
        try:
            return git("push", "-q")
        except subprocess.CalledProcessError:
            if intento == 3:
                raise
            time.sleep(3 * (intento + 1))


def publicar(red, entrada, canal, estado, hoy):
    ficha = estado.setdefault(red, {}).setdefault(entrada["id"], {})
    ficha.update(estado="revisar", fecha=hoy, intentos=ficha.get("intentos", 0) + 1)
    guardar(estado)  # sin constancia guardada no se envía
    r = pedir(MUTACION, {"input": datos(red, canal["id"], entrada)})["createPost"]
    if r.get("post"):
        ficha.update(estado="enviado", id=r["post"]["id"])
        print(f"{red}: enviado {entrada['id']} a {canal['name']}")
    else:  # Buffer no creó nada: se puede reintentar
        ficha.update(estado="rechazado", error=str(r.get("message"))[:200])
        print(f"::warning::{red}: Buffer rechazó {entrada['id']}: {r.get('message')}")
    guardar(estado)


def main(args):
    if args not in ([], ["--prueba"]):
        sys.exit(f"Opcion desconocida: {' '.join(args)}")
    estado, hoy = leer(ESTADO, {}), ahora_madrid().date().isoformat()
    cola, publicados = leer(AQUI / "reels" / "cola.json", []), leer(AQUI / "reels" / "publicados.json", {})
    lista, bien = None, True
    for red in os.environ.get("BUFFER_REDES", "youtube threads").split():
        entrada = toca(cola, publicados, estado.get(red, {}), hoy)
        if not entrada or (not args and estado.get("sin_canal", {}).get(red) == hoy):
            print(f"{red}: nada que publicar ahora")
            continue
        if args:
            print(red, datos(red, "(canal)", entrada))
            continue
        try:
            lista = canales() if lista is None else lista
            canal = elegir(lista, red, os.environ.get("BUFFER_MARCA", ""))
            if canal:
                publicar(red, entrada, canal, estado, hoy)
            else:
                estado.setdefault("sin_canal", {})[red] = hoy
                guardar(estado)
                print(f"{red}: sin conectar todavía en Buffer; se vuelve a mirar mañana")
        except (Fallo, OSError, subprocess.SubprocessError) as e:
            bien = False
            print(f"::warning::{red}: {e}")
    if not bien:
        sys.exit(1)


if __name__ == "__main__":
    main(sys.argv[1:])
