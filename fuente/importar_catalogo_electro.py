#!/usr/bin/env python3
"""Trae el catálogo de electrodomésticos de la web de Electromuebles E&C (electromuebleseyc.com) al sitio de COMERCIACOR.

Uso (desde la raíz del repositorio):
    python3 fuente/importar_catalogo_electro.py            # lo toma del repositorio electromuebles-eyc en GitHub
    python3 fuente/importar_catalogo_electro.py RUTA.json  # o de un archivo productos-challenger.json local

Qué hace:
  - lee la lista de productos (nombre, categoría, subcategoría, marca, garantía y foto);
  - descarga la foto de cada producto y la guarda en sitio/assets/img/catalogo/<id>.webp (400 × 400, fondo blanco).
    Las fotos se guardan en el sitio porque su política de seguridad solo permite imágenes propias. Una foto que ya
    está descargada no se vuelve a bajar (bórrela para forzarlo);
  - escribe sitio/assets/datos/catalogo-electro.json, que es lo que lee la página /catalogo/;
  - borra las fotos de productos que ya no están en el catálogo.
Después ejecute python3 fuente/generar.py y suba los cambios a GitHub.

Necesita Pillow (pip install Pillow).
"""
import io
import json
import sys
import urllib.request
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

from PIL import Image

RAIZ = Path(__file__).resolve().parent.parent
FOTOS = RAIZ / "sitio" / "assets" / "img" / "catalogo"
SALIDA = RAIZ / "sitio" / "assets" / "datos" / "catalogo-electro.json"
ORIGEN = "https://raw.githubusercontent.com/comerciacor-coder/electromuebles-eyc/main/productos-challenger.json"
IMG_CHALLENGER = "https://challengerco.vteximg.com.br/arquivos/ids/"
AGENTE = {"User-Agent": "Mozilla/5.0 (catalogo COMERCIACOR)"}


def leer(url_o_ruta):
    if url_o_ruta.startswith("http"):
        with urllib.request.urlopen(urllib.request.Request(url_o_ruta, headers=AGENTE), timeout=60) as r:
            return json.loads(r.read().decode("utf-8"))
    return json.loads(Path(url_o_ruta).read_text(encoding="utf-8"))


RAIZ_ELECTRO = "https://raw.githubusercontent.com/comerciacor-coder/electromuebles-eyc/main"
CARPETA_LOCAL = None  # carpeta del repositorio electromuebles-eyc cuando el catálogo se lee de un archivo local


def url_foto(p):
    # mismo criterio que la página de Electromuebles: "u" es la dirección completa (o una foto guardada en ese sitio,
    # si empieza por /); "i" es una foto de la tienda de Challenger
    if p.get("u"):
        if p["u"].startswith("/"):
            return (CARPETA_LOCAL / p["u"].lstrip("/")).as_uri() if CARPETA_LOCAL else RAIZ_ELECTRO + p["u"]
        return p["u"]
    k = p["i"].index("/")
    return IMG_CHALLENGER + p["i"][:k] + "-400-400" + p["i"][k:]


def bajar(p):
    destino = FOTOS / f'{p["id"]}.webp'
    if destino.exists() and destino.stat().st_size > 1000:
        return p["id"], "ya estaba"
    try:
        u = url_foto(p)
        with (urllib.request.urlopen(urllib.request.Request(u, headers=AGENTE), timeout=60) if u.startswith("http")
              else urllib.request.urlopen(u)) as r:
            img = Image.open(io.BytesIO(r.read()))
            img.load()
        img = img.convert("RGBA")
        img.thumbnail((400, 400), Image.LANCZOS)
        lienzo = Image.new("RGB", (400, 400), "white")
        lienzo.paste(img, ((400 - img.width) // 2, (400 - img.height) // 2), img)
        lienzo.save(destino, "WEBP", quality=80, method=6)
        return p["id"], "descargada"
    except Exception as ex:  # la página muestra el producto sin foto
        return p["id"], f"ERROR: {ex}"


def main():
    global CARPETA_LOCAL
    origen = sys.argv[1] if len(sys.argv) > 1 else ORIGEN
    if not origen.startswith("http"):
        CARPETA_LOCAL = Path(origen).resolve().parent
    productos = leer(origen)
    FOTOS.mkdir(parents=True, exist_ok=True)
    SALIDA.parent.mkdir(parents=True, exist_ok=True)
    with ThreadPoolExecutor(8) as ex:
        estados = dict(ex.map(bajar, productos))
    errores = {k: v for k, v in estados.items() if v.startswith("ERROR")}
    salida = []
    for p in productos:
        item = {"id": p["id"], "n": p["n"], "c": p["c"], "s": p.get("s", ""), "b": p.get("b") or "Challenger", "g": p.get("g", "")}
        if p["id"] not in errores:
            item["f"] = f'/assets/img/catalogo/{p["id"]}.webp'
        salida.append(item)
    SALIDA.write_text(json.dumps(salida, ensure_ascii=False, separators=(",", ":")), encoding="utf-8")
    vigentes = {f'{p["id"]}.webp' for p in productos}
    viejas = [f for f in FOTOS.glob("*.webp") if f.name not in vigentes]
    for f in viejas:
        f.unlink()
    nuevas = sum(1 for v in estados.values() if v == "descargada")
    print(f"{len(salida)} productos · {nuevas} fotos nuevas · {len(viejas)} fotos viejas borradas · {len(errores)} sin foto")
    for k, v in errores.items():
        print(f"  producto {k}: {v}")


if __name__ == "__main__":
    main()
