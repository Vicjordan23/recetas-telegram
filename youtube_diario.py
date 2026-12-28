"""Sube a YouTube, en público, los reels «video-…» de hoy cuando ya han salido en Facebook. Una vez cada uno.

El intento se guarda en reels/youtube.json (y en GitHub) ANTES de subir: si no se puede guardar, no se sube, y así nunca sale repetido."""
import datetime
import json
import os
import subprocess
import sys
import urllib.request
from pathlib import Path
from zoneinfo import ZoneInfo

ESTADO = Path("reels/youtube.json")
INTENTOS = 3


def titulo(entrada):
    """La primera línea del texto de Instagram; YouTube admite 100 letras y no admite < ni >."""
    texto = entrada["instagram"].split("\n")[0].replace("<", "").replace(">", "").strip()
    return (texto if len(texto) <= 91 else texto[:90].rsplit(" ", 1)[0] + "…") + " #Shorts"


def toca(cola, publicados, estado, hoy):
    """-> la primera entrada de hoy publicada en Facebook y sin subir, o None."""
    for e in cola:
        previo = estado.get(e["id"], {})
        if (e["id"].startswith("video-") and e["desde"][:10] == hoy
                and publicados.get(e["id"], {}).get("facebook", {}).get("estado") == "publicado"
                and previo.get("estado") != "subido" and previo.get("intentos", 0) < INTENTOS):
            return e
    return None


def guardar(estado, mensaje):
    ESTADO.write_text(json.dumps(estado, ensure_ascii=False, indent=1) + "\n", encoding="utf-8")
    if os.environ.get("GUARDAR_GIT") != "1":
        return
    git = lambda *a: subprocess.run(["git", *a], check=True)
    git("add", str(ESTADO))
    git("commit", "-qm", mensaje)
    git("pull", "--rebase", "--autostash", "-q")
    git("push", "-q")


def main():
    leer = lambda ruta: json.loads(Path(ruta).read_text(encoding="utf-8")) if Path(ruta).exists() else {}
    estado = leer(ESTADO)
    hoy = datetime.datetime.now(ZoneInfo("Europe/Madrid")).date().isoformat()
    e = toca(leer("reels/cola.json"), leer("reels/publicados.json"), estado, hoy)
    if not e:
        print("Nada que subir a YouTube")
        return
    casa = Path.home() / ".chollesla"
    casa.mkdir(exist_ok=True)
    for variable, archivo in (("YOUTUBE_CLIENTE", "youtube_cliente.json"), ("YOUTUBE_TOKEN", "youtube_token.json")):
        if not os.environ.get(variable):
            sys.exit(f"ERROR: falta {variable}")
        (casa / archivo).write_text(os.environ[variable], encoding="utf-8")
    urllib.request.urlretrieve(e["video"], "/tmp/reel.mp4")
    Path("/tmp/reel.txt").write_text(e["facebook"], encoding="utf-8")
    ficha = estado.setdefault(e["id"], {})
    ficha.update(estado="intentando", intentos=ficha.get("intentos", 0) + 1, fecha=hoy)
    guardar(estado, f"YouTube: intento de {e['id']}")
    r = subprocess.run([sys.executable, "youtube_api.py", "subir", "/tmp/reel.mp4", "--titulo", titulo(e), "--descripcion", "/tmp/reel.txt",
                        "--privacidad", "public", "--promocion", "--ia"], capture_output=True, text=True)
    print(r.stdout, r.stderr)
    ficha["estado"] = "subido" if r.returncode == 0 else "error"
    if "shorts/" in r.stdout:
        ficha["id"] = r.stdout.split("shorts/")[1].split()[0]
    guardar(estado, f"YouTube: {ficha['estado']} {e['id']}")
    sys.exit(r.returncode)


if __name__ == "__main__":
    main()
