#!/usr/bin/env python3
"""Genera las páginas HTML del sitio de COMERCIACOR a partir de catalogo.json
y de los textos legales en fuente/legal/.

Uso (desde la raíz del repositorio):
    python3 fuente/generar.py

El resultado queda en la carpeta sitio/, que es la que publica Render.
"""
import html
import json
import re
from datetime import date
from pathlib import Path
from urllib.parse import quote

RAIZ = Path(__file__).resolve().parent.parent
FUENTE = RAIZ / "fuente"
SITIO = RAIZ / "sitio"

datos = json.loads((FUENTE / "catalogo.json").read_text(encoding="utf-8"))
EMP = datos["empresa"]
DOMINIO = EMP["dominio"].rstrip("/")
e = html.escape
CUR = ' aria-current="page"'

ICONO_WA = (
    '<svg viewBox="0 0 24 24" aria-hidden="true" fill="currentColor"><path d="M12.04 2C6.58 2 2.13 6.45 2.13 11.91c0 1.75.46 3.45 1.32 '
    '4.95L2.05 22l5.25-1.38a9.9 9.9 0 0 0 4.74 1.2h.01c5.46 0 9.91-4.45 9.91-9.91A9.85 9.85 0 0 0 12.04 2Zm0 18.15h-.01a8.23 8.23 0 0 1-4.2-1.15l-.3-.18'
    '-3.12.82.83-3.04-.2-.31a8.2 8.2 0 0 1-1.26-4.38c0-4.54 3.7-8.24 8.25-8.24 2.2 0 4.27.86 5.83 2.42a8.18 8.18 0 0 1 2.41 5.83c0 4.54-3.7 8.23-8.23 '
    '8.23Zm4.52-6.16c-.25-.12-1.47-.72-1.69-.81-.23-.08-.39-.12-.56.13-.16.25-.64.81-.79.97-.14.17-.29.19-.54.06-.25-.12-1.05-.39-1.99-1.23-.74-.66-1.23'
    '-1.47-1.38-1.72-.14-.25-.01-.38.11-.51.11-.11.25-.29.37-.43.13-.15.17-.25.25-.42.08-.16.04-.31-.02-.43-.06-.12-.56-1.34-.76-1.84-.2-.48-.41-.42-.56'
    '-.43h-.48a.92.92 0 0 0-.67.31c-.23.25-.87.85-.87 2.07 0 1.22.89 2.4 1.01 2.56.12.17 1.75 2.67 4.24 3.74.59.26 1.05.41 1.41.52.59.19 1.13.16 1.56.1'
    '.48-.07 1.47-.6 1.67-1.18.21-.58.21-1.07.15-1.18-.06-.1-.22-.16-.47-.29Z"/></svg>'
)


def wa(texto=None):
    url = f"https://wa.me/{EMP['whatsapp']}"
    if texto:
        url += "?text=" + quote(texto)
    return url


def boton_wa(texto_mensaje, etiqueta, extra=""):
    return (f'<a class="boton boton-wa {extra}" href="{e(wa(texto_mensaje))}" target="_blank" rel="noopener">'
            f'{ICONO_WA}<span>{e(etiqueta)}</span></a>')


def nav(actual):
    marcas = "".join(
        f'<a href="/{m["slug"]}/"{CUR if actual == m["slug"] else ""}>{e(m["nombre"])}</a>'
        for m in datos["marcas_motos"]
    )
    def act(slug):
        return ' aria-current="page"' if actual == slug else ""
    return f"""
<header class="encabezado">
  <div class="contenedor">
    <a class="logo" href="/" aria-label="COMERCIACOR, ir al inicio"><img src="/assets/img/logo-comerciacor.png" alt="COMERCIACOR S.A.S." width="611" height="135"></a>
    <button class="menu-btn" type="button" aria-expanded="false" aria-controls="nav">Menú</button>
    <nav class="nav" id="nav" aria-label="Principal">
      <a href="/"{act("inicio")}>Inicio</a>
      <details>
        <summary>Motos</summary>
        <div class="submenu"><a href="/motos/"{CUR if actual == "motos" else ""}>Todas: filtrar y comparar</a>{marcas}</div>
      </details>
      <a href="/catalogo/"{act("catalogo")}>Electrodomésticos</a>
      <a href="/medios-de-pago/"{act("medios-de-pago")}>Medios de pago</a>
      <a href="/paz-y-salvo/"{act("paz-y-salvo")}>Paz y salvo</a>
      <details class="sub-der">
        <summary{act("atencion") or act("faq")}>Atención al cliente</summary>
        <div class="submenu"><a href="/atencion-al-cliente/#pqrs">Radicar PQRS</a><a href="/atencion-al-cliente/#garantia">Solicitar garantía</a><a href="/atencion-al-cliente/#servicio-tecnico">Servicio técnico</a><a href="/atencion-al-cliente/#consultar">Consultar radicado</a><a href="/preguntas-frecuentes/"{CUR if actual == "faq" else ""}>Preguntas frecuentes</a></div>
      </details>
      <a href="/conocenos/"{act("conocenos")}>Conócenos</a>
    </nav>
  </div>
</header>"""


def pie():
    anio = date.today().year
    return f"""
<footer class="pie">
  <div class="contenedor">
    <div class="pie-grid">
      <div>
        <span class="pie-logo"><img src="/assets/img/logo-comerciacor.png" alt="COMERCIACOR S.A.S." width="611" height="135" loading="lazy"></span>
        <p>Crédito para motocicletas, electrodomésticos y tecnología. Detrás de todos nuestros productos hay servicio, calidad y garantía.</p>
        <p>{e(EMP["nombre"])} · NIT {e(EMP["nit"])}</p>
      </div>
      <div>
        <h2>Contacto</h2>
        <ul>
          <li>WhatsApp: <a href="{e(wa())}" target="_blank" rel="noopener">{e(EMP["whatsapp_visible"])}</a></li>
          <li>Instagram: <a href="https://www.instagram.com/{e(EMP["instagram"])}/" target="_blank" rel="noopener">@{e(EMP["instagram"])}</a></li>
          <li><a href="/medios-de-pago/">Medios de pago</a></li>
          <li><a href="/paz-y-salvo/">Solicitar paz y salvo</a></li>
          <li><a href="/atencion-al-cliente/">Atención al cliente y PQRS</a></li>
          <li><a href="/preguntas-frecuentes/">Preguntas frecuentes</a></li>
          <li><a href="/conocenos/">Conócenos</a></li>
        </ul>
      </div>
      <div>
        <h2>Legal</h2>
        <ul>
          <li><a href="/autorizacion-consulta/">Autorización de consulta</a></li>
          <li><a href="/politica-de-privacidad/">Política de privacidad</a></li>
          <li><a href="/terminos-y-condiciones/">Términos y condiciones</a></li>
          <li><a href="/politica-de-garantias-electrodomesticos/">Política de garantías de electrodomésticos</a></li>
          <li><a href="/politica-de-garantias-motos/">Política de garantías de motos</a></li>
          <li><a href="/politica-datos-personales/">Política de datos personales</a></li>
        </ul>
      </div>
    </div>
    <div class="pie-final">© {anio} {e(EMP["nombre"])} Todos los derechos reservados.</div>
  </div>
</footer>
<a class="wa-flotante" href="{e(wa("Hola, quiero información sobre el crédito con COMERCIACOR."))}" target="_blank" rel="noopener" aria-label="Escríbenos por WhatsApp">{ICONO_WA}</a>
<script src="/assets/js/main.js" defer></script>"""


def con_version(doc):
    """Agrega ?v=<huella del archivo> a los CSS y JS propios. Render guarda /assets/* en caché por 7 días: sin la
    huella, un navegador con el CSS viejo pinta mal las páginas nuevas (por ejemplo, logos gigantes)."""
    import hashlib, re as _re
    def _v(m):
        f = SITIO / m.group(1).lstrip("/")
        h = hashlib.md5(f.read_bytes()).hexdigest()[:8] if f.exists() else "0"
        return f'"{m.group(1)}?v={h}"'
    return _re.sub(r'"(/assets/(?:css|js)/[\w.-]+\.(?:css|js))"', _v, doc)


def pagina(ruta, titulo, descripcion, actual, cuerpo, extra_head=""):
    url = DOMINIO + ruta
    doc = f"""<!doctype html>
<html lang="es-CO">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>{e(titulo)}</title>
<meta name="description" content="{e(descripcion)}">
<link rel="canonical" href="{e(url)}">
<meta property="og:type" content="website">
<meta property="og:locale" content="es_CO">
<meta property="og:site_name" content="COMERCIACOR">
<meta property="og:title" content="{e(titulo)}">
<meta property="og:description" content="{e(descripcion)}">
<meta property="og:url" content="{e(url)}">
<meta property="og:image" content="{DOMINIO}/assets/img/banner-comerciacor.webp">
<meta name="theme-color" content="#163356">
<link rel="icon" href="/favicon.svg" type="image/svg+xml">
<link rel="preconnect" href="https://fonts.googleapis.com">
<link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>
<link href="https://fonts.googleapis.com/css2?family=Barlow+Condensed:wght@600;700&family=Barlow:wght@400;500;600&display=swap" rel="stylesheet">
<link rel="stylesheet" href="/assets/css/estilos.css">
{extra_head}
</head>
<body>
<a class="saltar" href="#contenido">Saltar al contenido</a>
{nav(actual)}
<main id="contenido">
{cuerpo}
</main>
{pie()}
</body>
</html>
"""
    doc = con_version(doc)
    destino = SITIO / ruta.strip("/") / "index.html" if ruta != "/" else SITIO / "index.html"
    destino.parent.mkdir(parents=True, exist_ok=True)
    destino.write_text(doc, encoding="utf-8")
    return ruta


rutas = []

# ---------------- Inicio ----------------
logos = ""
for m in datos["marcas_motos"]:
    if m.get("grupos") and m.get("logos_en_inicio"):
        # Las marcas de Auteco enlazan a su sección dentro de la página /auteco/
        for g in m["grupos"]:
            img = SITIO / "assets" / "img" / "marcas" / f'{g["slug"]}.webp'
            if img.exists():
                logos += f'<a class="marca" href="/{m["slug"]}/#{g["slug"]}"><img src="/assets/img/marcas/{g["slug"]}.webp" alt="{e(g["nombre"])}" loading="lazy"></a>'
            else:
                logos += f'<a class="marca marca-texto" href="/{m["slug"]}/#{g["slug"]}">{e(g["nombre"])}</a>'
    else:
        logos += f'<a class="marca" href="/{m["slug"]}/"><img src="/assets/img/marcas/{m["logo"]}.webp" alt="{e(m["nombre"])}" loading="lazy"></a>'

ld = {
    "@context": "https://schema.org",
    "@type": "Store",
    "name": "COMERCIACOR S.A.S.",
    "url": DOMINIO,
    "logo": DOMINIO + "/assets/img/logo-comerciacor.png",
    "image": DOMINIO + "/assets/img/banner-comerciacor.webp",
    "telephone": "+" + EMP["whatsapp"],
    "taxID": EMP["nit"],
    "description": "Crédito para motocicletas, electrodomésticos y tecnología en Colombia.",
    "sameAs": [f"https://www.instagram.com/{EMP['instagram']}/"],
}

def catalogo_inicio():
    """Sección del inicio con las categorías del catálogo de electrodomésticos (enlazan a /catalogo/)."""
    ruta = SITIO / "assets" / "datos" / "catalogo-electro.json"
    if not ruta.exists():
        return ""
    prods = json.loads(ruta.read_text(encoding="utf-8"))
    # categoría del catálogo, nombre visible y subcategoría de la que sale la foto (la del primer producto con foto)
    elegidas = [("Refrigeración", "Neveras", "Neveras"), ("Lavado", "Lavadoras", None), ("Televisores", "Televisores", None),
                ("Cocina", "Estufas y hornos", "Estufas de Piso"), ("Combos", "Combos", None), ("Aires Acondicionados", "Aires acondicionados", "Split Inverter")]
    tarjetas = ""
    for cat, nombre, sub in elegidas:
        de_cat = [p for p in prods if p["c"] == cat]
        con_foto = [p for p in de_cat if p.get("f") and p["s"] == sub] or [p for p in de_cat if p.get("f")]
        if not de_cat or not con_foto:
            continue
        n = len(de_cat)
        tarjetas += (f'<a class="cat-inicio" href="/catalogo/?c={quote(cat)}">'
                     f'<span class="cat-inicio-foto"><img src="{e(con_foto[0]["f"])}" alt="" width="400" height="400" loading="lazy"></span>'
                     f'<span class="cat-inicio-nombre">{e(nombre)}</span>'
                     f'<span class="cat-inicio-n">{n} {"referencia" if n == 1 else "referencias"}</span></a>')
    cuenta = {m: sum(1 for p in prods if p["b"] == m) for m in {p["b"] for p in prods}}
    marcas = sorted([m for m, n in cuenta.items() if n >= 5], key=lambda m: -cuenta[m])  # solo marcas con varias referencias
    return f"""
<section class="seccion" id="electrodomesticos" style="padding-top:0">
  <div class="contenedor">
    <div class="intro">
      <h2>Electrodomésticos a crédito</h2>
      <p>Más de {len(prods) // 10 * 10} referencias {e(", ".join(marcas[:-1]) + " y " if len(marcas) > 1 else "")}{e(marcas[-1])}: neveras, lavadoras, televisores, estufas, hornos y más, con garantía de fábrica.</p>
    </div>
    <div class="cats-inicio">{tarjetas}</div>
    <div class="acciones"><a class="boton boton-azul" href="/catalogo/">Ver todo el catálogo</a>{boton_wa("Hola, quiero cotizar un electrodoméstico a crédito.", "Cotizar por WhatsApp")}</div>
  </div>
</section>"""


inicio = f"""
<section class="portada">
  <div class="contenedor">
    <div>
      <h1>Financia tu moto fácil y rápido</h1>
      <p class="lead">En COMERCIACOR tienes crédito para motocicleta, electrodomésticos y tecnología. Detrás de cada producto hay servicio, calidad y garantía.</p>
      <div class="acciones">
        {boton_wa("Hola, quiero cotizar una moto a crédito.", "Cotizar por WhatsApp")}
        <a class="boton boton-linea" href="#marcas">Ver motos</a>
      </div>
    </div>
    <div class="portada-visual">
      <img src="/assets/img/portada-moto.webp" alt="Motocicleta Bajaj Pulsar NS 160 FI" width="800" height="600" fetchpriority="high">
      <div class="carretera" aria-hidden="true"></div>
      <a class="placa" href="{e(wa("Hola, quiero información sobre el crédito para moto."))}" target="_blank" rel="noopener" aria-label="Escríbenos por WhatsApp al {e(EMP['whatsapp_visible'])}">
        <span class="placa-numero">{e(EMP["whatsapp_visible"])}</span>
        <span class="placa-pie">ESCRÍBENOS POR WHATSAPP</span>
      </a>
    </div>
  </div>
</section>

<section class="seccion" id="marcas">
  <div class="contenedor">
    <div class="intro">
      <h2>Las marcas que financiamos</h2>
      <p>Elige la marca para ver los modelos disponibles y pide tu cotización con crédito.</p>
    </div>
    <div class="marcas">{logos}</div>
  </div>
</section>

{catalogo_inicio()}
<section class="seccion seccion-oscura">
  <div class="contenedor">
    <div class="intro">
      <h2>Cómo sacar tu moto a crédito</h2>
    </div>
    <ol class="pasos">
      <li><h3>Escoge tu moto</h3><p>Revisa los modelos por marca y elige la que mejor se ajusta a ti.</p></li>
      <li><h3>Escríbenos por WhatsApp</h3><p>Te enviamos la cotización y te contamos qué necesitas para el estudio de crédito.</p></li>
      <li><h3>Autoriza la consulta</h3><p>Con tu <a href="/autorizacion-consulta/" style="color:#fff">autorización de consulta</a> revisamos tu solicitud y te damos respuesta.</p></li>
    </ol>
  </div>
</section>

<section class="seccion">
  <div class="contenedor dividido">
    <img src="/assets/img/pagos.webp" alt="Pago con tarjeta en datáfono" width="900" height="449" loading="lazy">
    <div>
      <h2>Medios de pago</h2>
      <ul class="lista-pagos">
        <li>Transferencia o consignación a nuestras cuentas corrientes Bancolombia, Banco de Occidente o Davivienda.</li>
        <li>Tarjeta de crédito con enlace de pago Wompi: pídelo por WhatsApp.</li>
        <li>Tu cupo ADDI.</li>
      </ul>
      <div class="mp-logos mp-logos-sm" aria-label="Aceptamos Visa, Mastercard, American Express y ADDI">
        <span class="mp-logo mp-visa"><img src="/assets/img/pagos/visa.svg" alt="Visa" width="96" height="44"></span>
        <span class="mp-logo"><img src="/assets/img/pagos/mastercard.svg" alt="Mastercard" width="70" height="44"></span>
        <span class="mp-logo mp-amex"><img src="/assets/img/pagos/amex.svg" alt="American Express" width="44" height="44"></span>
        <span class="mp-logo mp-addi"><img src="/assets/img/pagos/addi.svg" alt="Addi" width="78" height="30"></span>
      </div>
      <a class="boton boton-linea" href="/medios-de-pago/">Ver medios de pago</a>
    </div>
  </div>
</section>

<section class="seccion" style="padding-top:0">
  <div class="contenedor dividido">
    <div>
      <h2>Servicio al cliente</h2>
      <p>Escríbenos por WhatsApp al {e(EMP["whatsapp_visible"])} para consultar tu estado de cuenta, tramitar una garantía o enviar tu soporte de pago. Por el mismo medio te enviamos tu recibo.</p>
      {boton_wa("Hola, necesito ayuda con mi cuenta.", "Hablar con servicio al cliente")}
    </div>
    <img src="/assets/img/servicio.webp" alt="Asesora de servicio al cliente" width="900" height="449" loading="lazy">
  </div>
</section>
"""

# ---------------- Promoción flotante (solo en el inicio) ----------------
PROMO = datos.get("promocion") or {}


def promo_vigente():
    return bool(PROMO.get("activa")) and date.today().isoformat() <= PROMO.get("hasta", "")


def banner_promo():
    if not promo_vigente():
        return ""
    return f"""
<aside class="promo" id="promo" data-hasta="{e(PROMO['hasta'])}" aria-label="{e(PROMO['etiqueta'])}" hidden>
  <button class="promo-cerrar" type="button" aria-label="Cerrar aviso">&times;</button>
  <p class="promo-etiqueta"><svg viewBox="0 0 24 24" aria-hidden="true"><path d="M20 12v9H4v-9M2 7h20v5H2zM12 21V7M12 7H7.5a2.5 2.5 0 1 1 0-5C11 2 12 7 12 7zM12 7h4.5a2.5 2.5 0 1 0 0-5C13 2 12 7 12 7z"/></svg>{e(PROMO['etiqueta'])}</p>
  <p class="promo-titulo">{e(PROMO['titulo'])}</p>
  <p class="promo-texto">{e(PROMO['texto'])}</p>
  <div class="promo-acciones">
    <a class="promo-boton" href="{e(wa(PROMO['mensaje_wa']))}" target="_blank" rel="noopener">{ICONO_WA}<span>{e(PROMO['boton'])}</span></a>
    <a class="promo-condiciones" href="/{e(PROMO['slug'])}/">Ver condiciones</a>
  </div>
</aside>"""

inicio += banner_promo()

# ---------------- Aviso de horarios especiales (solo en el inicio, debajo de la portada) ----------------
AVISO = datos.get("aviso_horarios") or {}


def aviso_horarios():
    if not AVISO.get("activo") or date.today().isoformat() > AVISO.get("hasta", ""):
        return ""
    filas = "".join(f"<li><b>{e(d)}</b><span>{e(h)}</span></li>" for d, h in AVISO["filas"])
    alt = AVISO["titulo"] + ": " + "; ".join(f"{d}, {h}" for d, h in AVISO["filas"]) + ". " + AVISO["mensaje"]
    return f"""
<section class="seccion aviso-horarios" id="horarios" data-ocultar-despues="{e(AVISO['hasta'])}" aria-labelledby="horarios-titulo">
  <div class="contenedor aviso-horarios-in">
    <img src="/assets/img/{e(AVISO['img'])}" alt="{e(alt)}" width="1080" height="1350" loading="lazy">
    <div>
      <p class="aviso-etiqueta">Fin de año</p>
      <h2 id="horarios-titulo">{e(AVISO['titulo'])}</h2>
      <ul class="aviso-lista">{filas}</ul>
      <p class="aviso-mensaje">{e(AVISO['mensaje'])}</p>
    </div>
  </div>
</section>
"""


inicio = inicio.replace('<section class="seccion" id="marcas">', aviso_horarios() + '<section class="seccion" id="marcas">', 1)

rutas.append(pagina(
    "/", "COMERCIACOR | Crédito para motos, electrodomésticos y tecnología",
    "Financia tu moto fácil y rápido con COMERCIACOR. Crédito para motos Bajaj, Honda, AKT, Hero, Victory, TVS, Kymco, Yamaha y Suzuki, electrodomésticos y tecnología.",
    "inicio", inicio,
    f'<script type="application/ld+json">{json.dumps(ld, ensure_ascii=False)}</script>'))

# ---------------- Marcas de motos ----------------
def tarjeta(mod, etiqueta_marca, nivel="h2"):
    """Tarjeta de un modelo. etiqueta_marca es la marca que se muestra (Bajaj, Victory, TVS...)."""
    base = etiqueta_marca.split()[0]
    nombre_completo = mod["nombre"] if mod["nombre"].lower().startswith(base.lower()) else f'{base} {mod["nombre"]}'
    tipo = mod.get("tipo", "moto")
    ficha = ""
    if mod.get("specs"):
        filas = "".join(f"<dt>{e(k)}</dt><dd>{e(v)}</dd>" for k, v in mod["specs"])
        ficha = f'<details class="ficha"><summary>Características técnicas</summary><dl>{filas}</dl></details>'
    nota = f'<p class="moto-nota">{e(mod["nota"])}</p>' if mod.get("nota") else ""
    etiqueta_tipo = "" if tipo == "moto" else f' · {tipo.capitalize()}'
    clase = mod.get("clase", "")
    return f"""
      <article class="moto" data-id="{e(mod["img"])}" data-clase="{e(clase)}" data-marca="{e(etiqueta_marca)}" data-fab="{e(mod["fabricante"])}">
        <div class="moto-foto"><img src="/assets/img/motos/{mod["img"]}.webp" alt="{e(tipo.capitalize())} {e(nombre_completo)}" loading="lazy"></div>
        <div class="moto-cuerpo">
          <p class="moto-marca">{e(etiqueta_marca)}{e(etiqueta_tipo)}{f' · {e(clase)}' if clase and tipo == "moto" else ""}</p>
          <{nivel}>{e(mod["nombre"])}</{nivel}>
          {nota}{ficha}
          <div class="moto-acciones">
            {boton_wa(f"Hola, quiero cotizar la {tipo} {nombre_completo} a crédito.", "Cotizar a crédito")}
            <a class="enlace-fab" href="{e(mod["fabricante"])}" target="_blank" rel="noopener">Ver ficha del fabricante</a>
            <label class="comparar"><input type="checkbox" class="comparar-chk" value="{e(mod["img"])}"> <span>Comparar</span></label>
          </div>
        </div>
      </article>"""


CLASES = ["Calle", "Semiautomática", "Automática", "Sport", "Enduro", "Motocarro"]


def filtro_tipos(modelos, id_cuenta="motos-cuenta"):
    presentes = [c for c in CLASES if any(m.get("clase") == c for m in modelos)]
    if len(presentes) < 2:
        return ""
    fichas = "".join(f'<button type="button" data-valor="{e(c)}" aria-pressed="false">{e(c)}</button>' for c in presentes)
    return f"""
<div class="motos-herramientas">
  <div class="contenedor">
    <div class="motos-filtro" data-filtro="clase" role="group" aria-label="Filtrar por tipo de moto"><span class="motos-filtro-titulo">Tipo:</span><button type="button" data-valor="" aria-pressed="true">Todas</button>{fichas}</div>
    <p class="motos-cuenta" id="{id_cuenta}" aria-live="polite"></p>
  </div>
</div>"""


for marca in datos["marcas_motos"]:
    filtro = '<a href="/motos/">Todas</a>' + "".join(
        f'<a href="/{m["slug"]}/"{CUR if m["slug"] == marca["slug"] else ""}>{e(m["nombre"])}</a>'
        for m in datos["marcas_motos"]
    )
    if marca.get("grupos"):
        saltos = "".join(f'<a href="#{g["slug"]}">{e(g["nombre"])}</a>' for g in marca["grupos"])
        secciones = []
        for g in marca["grupos"]:
            n = len(g["modelos"])
            secciones.append(f"""
<section class="seccion grupo" id="{g["slug"]}" aria-labelledby="titulo-{g["slug"]}">
  <div class="contenedor">
    <div class="grupo-cabecera">
      <h2 class="placa placa-grupo" id="titulo-{g["slug"]}">{e(g["nombre"])}</h2>
      <p>{n} {"modelo" if n == 1 else "modelos"}</p>
    </div>
    <div class="catalogo">{"".join(tarjeta(m, g.get("etiqueta", g["nombre"]), "h3") for m in g["modelos"])}
    </div>
  </div>
</section>""")
        contenido = "".join(secciones)
        intro = e(marca.get("descripcion", ""))
        extra_nav = f'<nav class="filtro-marcas saltos" aria-label="Marcas en esta página">{saltos}</nav>'
        todos = [m for g in marca["grupos"] for m in g["modelos"]]
    else:
        contenido = f"""
<section class="seccion">
  <div class="contenedor">
    <div class="catalogo">{"".join(tarjeta(m, marca["nombre"]) for m in marca["modelos"])}
    </div>
  </div>
</section>"""
        intro = "Pregunta por tu crédito para moto y cotiza con nosotros por WhatsApp."
        extra_nav = ""
        todos = marca["modelos"]
    cuerpo = f"""
<section class="cabecera-pagina">
  <div class="contenedor">
    <p class="migas"><a href="/">Inicio</a> / <a href="/motos/">Motos</a> / {e(marca["nombre"])}</p>
    <h1 class="placa placa-titulo">{e(marca["nombre"])}</h1>
    <p>{intro}</p>
    {extra_nav}
    <nav class="filtro-marcas" aria-label="Otras marcas">{filtro}</nav>
  </div>
</section>{filtro_tipos(todos)}{contenido}"""
    modelos = ", ".join(m["nombre"] for m in todos[:4])
    nombre_seo = marca.get("nombre_seo", marca["nombre"])
    if marca.get("grupos") and not marca.get("nombre_seo"):
        partes = [g["nombre"] for g in marca["grupos"]]
        nombre_seo = ", ".join(partes[:-1]) + " y " + partes[-1]
    rutas.append(pagina(
        f'/{marca["slug"]}/', f'Motos {nombre_seo} a crédito | COMERCIACOR',
        f'Compra tu moto {nombre_seo} a crédito con COMERCIACOR: {modelos} y más. Cotiza por WhatsApp.',
        marca["slug"], cuerpo, '<script src="/assets/js/motos.js" defer></script>'))

# ---------------- Todas las motos: filtro por tipo y marca, y comparador ----------------
todas = []
for marca in datos["marcas_motos"]:
    if marca.get("grupos"):
        for g in marca["grupos"]:
            todas += [(m, g.get("etiqueta", g["nombre"])) for m in g["modelos"]]
    else:
        todas += [(m, marca["nombre"]) for m in marca["modelos"]]
etiquetas = list(dict.fromkeys(et for _, et in todas))
fichas_marca = "".join(f'<button type="button" data-valor="{e(et)}" aria-pressed="false">{e(et)}</button>' for et in etiquetas)
filtros = filtro_tipos([m for m, _ in todas]).replace(
    '<p class="motos-cuenta"',
    f'<div class="motos-filtro" data-filtro="marca" role="group" aria-label="Filtrar por marca"><span class="motos-filtro-titulo">Marca:</span><button type="button" data-valor="" aria-pressed="true">Todas</button>{fichas_marca}</div>\n    <p class="motos-cuenta"')
cuerpo = f"""
<section class="cabecera-pagina">
  <div class="contenedor">
    <p class="migas"><a href="/">Inicio</a> / Motos</p>
    <h1>Todas las motos a crédito</h1>
    <p>Filtra por tipo de moto y por marca, y compara las fichas técnicas de hasta 3 modelos. Cuando elijas, cotiza tu crédito por WhatsApp.</p>
  </div>
</section>{filtros}
<section class="seccion">
  <div class="contenedor">
    <div class="catalogo">{"".join(tarjeta(m, et, "h2") for m, et in todas)}
    </div>
    <p class="cat-legal">Fichas técnicas tomadas de las páginas oficiales de cada marca; pueden cambiar sin previo aviso. Confirma los datos con un asesor o en la ficha del fabricante.</p>
  </div>
</section>"""
rutas.append(pagina("/motos/", "Motos a crédito: filtra por tipo y compara | COMERCIACOR",
                    f"{len(todas)} motos a crédito de Bajaj, Honda, Yamaha, Suzuki, AKT, Hero, Victory, TVS y más. Filtra por calle, semiautomática, automática, sport o enduro y compara fichas técnicas.",
                    "motos", cuerpo, '<script src="/assets/js/motos.js" defer></script>'))

# ---------------- Tecnología (retirada) ----------------
# La pestaña Tecnología se quitó del menú (enero de 2027). /tecnologia/ queda como una página que lleva al catálogo de
# electrodomésticos, para no romper enlaces viejos; no va en el sitemap.
(SITIO / "tecnologia").mkdir(exist_ok=True)
(SITIO / "tecnologia" / "index.html").write_text(
    '<!doctype html>\n<html lang="es"><head><meta charset="utf-8"><meta name="robots" content="noindex">'
    '<meta http-equiv="refresh" content="0; url=/catalogo/"><link rel="canonical" href="' + DOMINIO + '/catalogo/">'
    '<title>Electrodomésticos a crédito | COMERCIACOR</title></head>'
    '<body><p>Esta página ahora está en <a href="/catalogo/">Electrodomésticos</a>.</p></body></html>\n', encoding="utf-8")

# ---------------- Catálogo de electrodomésticos ----------------
# Los productos salen de sitio/assets/datos/catalogo-electro.json (el mismo catálogo de la web de Electromuebles E&C,
# traído con fuente/importar_catalogo_electro.py). La página los pinta con assets/js/catalogo.js.
cat_path = SITIO / "assets" / "datos" / "catalogo-electro.json"
cat_n = len(json.loads(cat_path.read_text(encoding="utf-8"))) if cat_path.exists() else 0
cuerpo = f"""
<section class="cabecera-pagina">
  <div class="contenedor">
    <p class="migas"><a href="/">Inicio</a> / Electrodomésticos</p>
    <h1>Catálogo de electrodomésticos a crédito</h1>
    <p>Más de {cat_n // 10 * 10} referencias: televisores, neveras, lavadoras, estufas, hornos, campanas, calentadores, aires y combos Challenger, Samsung, LG, Haceb, Mabe, Midea y más, con garantía de fábrica. Elige tu producto y cotiza tu crédito por WhatsApp.</p>
  </div>
</section>
<div class="cat-herramientas">
  <div class="contenedor">
    <label class="cat-buscar"><span class="visualmente-oculto">Buscar productos</span>
      <input id="cat-q" type="search" placeholder="Buscar: nevera Haceb, lavadora 18 kg, 55 pulgadas…" autocomplete="off"></label>
    <div class="cat-fichas" id="cat-cats" role="group" aria-label="Categorías"></div>
    <div class="cat-fichas cat-sub" id="cat-marcas" role="group" aria-label="Marcas"></div>
    <div class="cat-fichas cat-sub" id="cat-subs" role="group" aria-label="Subcategorías"></div>
  </div>
</div>
<section class="seccion cat-seccion">
  <div class="contenedor" id="cat" data-wa="{e(EMP["whatsapp"])}" data-datos="/assets/datos/catalogo-electro.json">
    <p class="cat-cuenta" id="cat-cuenta" aria-live="polite">Cargando productos…</p>
    <noscript><p>Para ver el catálogo active JavaScript, o escríbanos por WhatsApp y le enviamos las referencias.</p></noscript>
    <div class="cat-grid" id="cat-grid"></div>
    <div class="cat-nota">
      <div><h2>¿No encuentras lo que buscas?</h2><p>Pregúntanos por otras referencias, colores y disponibilidad.</p></div>
      {boton_wa("Hola, busco un electrodoméstico que no vi en el catálogo.", "Preguntar por WhatsApp")}
    </div>
    <p class="cat-legal">Las marcas mencionadas son propiedad de sus respectivos titulares. Imágenes de referencia; el producto puede variar. Precios, cuotas y disponibilidad se confirman con un asesor.</p>
  </div>
</section>"""
rutas.append(pagina("/catalogo/", "Catálogo de electrodomésticos a crédito | COMERCIACOR",
                    "Televisores, neveras, lavadoras, estufas, hornos, campanas, aires y más a crédito: Challenger, Samsung, LG, Haceb, Mabe y Midea. Cotiza por WhatsApp con COMERCIACOR.",
                    "catalogo", cuerpo, '<script src="/assets/js/catalogo.js" defer></script>'))

# ---------------- Atención al cliente: PQRS, garantías, servicio técnico y consulta de radicado ----------------
# Los formularios hablan con el CRM (crm.comerciacor.com/publico/atencion/...): la PQRS entra a Clientes → PQRS y la
# garantía al módulo de Garantías. Las listas de tipo de producto y marca son las mismas del módulo de garantías del CRM.
TIPOS_PQRS = [("Petición", "Solicitas información, un documento o una actuación de nuestra parte."),
              ("Queja", "Nos cuentas tu inconformidad con la atención o el servicio que recibiste."),
              ("Reclamo", "Pides que corrijamos algo: un cobro, un pago, la entrega o el estado de tu producto."),
              ("Sugerencia", "Nos propones una idea para mejorar."),
              ("Felicitación", "Nos cuentas lo que hicimos bien.")]
TIPOS_PRODUCTO = ["Nevera", "Lavadora", "Colchón", "Closet", "Estufa", "Equipo de sonido", "Televisor", "Aire acondicionado", "Congeladores", "Otros"]
MARCAS_PRODUCTO = ["Challenger", "Mabe", "Haceb", "Primaflex", "Ram", "Kalley", "Caixun", "Otra"]
# Servicio técnico autorizado: enlaces a los sitios oficiales de cada marca
SERVICIO_ELECTRO = [("Challenger", "https://www.challenger.com.co"), ("Haceb", "https://www.haceb.com"), ("Mabe", "https://www.mabe.com.co"),
                    ("Samsung", "https://www.samsung.com/co/support/"), ("LG", "https://www.lg.com/co/soporte"), ("Kalley", "https://www.kalley.com.co")]
SERVICIO_MOTOS = [("Bajaj", "https://www.auteco.com.co"), ("Honda", "https://motos.honda.com.co"), ("Yamaha", "https://www.incolmotos-yamaha.com.co"),
                  ("Suzuki", "https://www.suzuki.com.co"), ("AKT", "https://aktmotos.com")]


def campo(id_, nombre, etiqueta, tipo="text", extra="", ayuda="", req=True):
    return (f'<div class="ps-campo"><label for="{id_}">{e(etiqueta)}{"" if req else " <span class=opc>(opcional)</span>"}</label>'
            f'<input id="{id_}" name="{nombre}" type="{tipo}" {extra}>'
            + (f'<span class="ps-ayuda">{e(ayuda)}</span>' if ayuda else "") + f'<span class="ps-err" data-err="{nombre}"></span></div>')


def lista(id_, nombre, etiqueta, opciones, vacio):
    ops = "".join(f"<option>{e(o)}</option>" for o in opciones)
    return (f'<div class="ps-campo"><label for="{id_}">{e(etiqueta)}</label><select id="{id_}" name="{nombre}"><option value="">{e(vacio)}</option>{ops}</select>'
            f'<span class="ps-err" data-err="{nombre}"></span></div>')


def datos_cliente(p):
    return "".join([
        '<div class="at-fila">', campo(f"{p}-nombre", "nombre", "Nombres y apellidos", extra='autocomplete="name" maxlength="120"'),
        campo(f"{p}-cedula", "cedula", "Número de cédula", extra='inputmode="numeric" autocomplete="off" maxlength="15"'), '</div>',
        '<div class="at-fila">', campo(f"{p}-celular", "celular", "Celular", "tel", 'inputmode="numeric" autocomplete="tel" maxlength="13" placeholder="3001234567"'),
        campo(f"{p}-correo", "correo", "Correo electrónico", "email", 'autocomplete="email" maxlength="120"', "Aquí te llega el radicado y la respuesta."), '</div>',
    ])


def autoriza(texto):
    return (f'<label class="ps-check"><input type="checkbox" name="acepta"> <span>{texto}, según su <a href="/politica-datos-personales/" target="_blank" rel="noopener">política de tratamiento de datos personales</a>.</span></label>'
            '<span class="ps-err" data-err="acepta"></span>')


marcas_servicio = lambda l: "".join(f'<a class="at-marca" href="{e(u)}" target="_blank" rel="noopener"><strong>{e(n)}</strong><span>Sitio oficial ↗</span></a>' for n, u in l)
cuerpo = f"""
<section class="cabecera-pagina">
  <div class="contenedor">
    <p class="migas"><a href="/">Inicio</a> / Atención al cliente</p>
    <h1>Atención al cliente</h1>
    <p>Estamos para ayudarte. Radica tu petición, queja o reclamo, solicita la garantía de tu producto o consulta el estado de tu solicitud.</p>
    <div class="at-accesos">
      <a href="#pqrs"><strong>PQRS</strong><span>Peticiones, quejas, reclamos, sugerencias y felicitaciones</span></a>
      <a href="#garantia"><strong>Garantías</strong><span>Solicita la garantía de un producto que compraste con nosotros</span></a>
      <a href="#servicio-tecnico"><strong>Servicio técnico</strong><span>Servicio autorizado de las marcas que vendemos</span></a>
      <a href="#consultar"><strong>Consultar radicado</strong><span>Revisa el estado y la respuesta de tu solicitud</span></a>
    </div>
  </div>
</section>

<section class="seccion" id="pqrs">
  <div class="contenedor ps-grid">
    <div class="ps-caja">
      <h2 class="at-titulo">Radica tu PQRS</h2>
      <form id="at-pqrs" class="ps-form" novalidate>
        {lista("pq-tipo", "tipo", "Tipo de solicitud", [t for t, _ in TIPOS_PQRS], "Selecciona")}
        {datos_cliente("pq")}
        <div class="at-fila">{campo("pq-ciudad", "ciudad", "Ciudad o municipio", extra='autocomplete="address-level2" maxlength="80"', req=False)}
        {campo("pq-ref", "referencia", "Obligación, factura o producto", extra='maxlength="120"', ayuda="Si tu solicitud es sobre un crédito o una compra.", req=False)}</div>
        <div class="ps-campo"><label for="pq-mensaje">Cuéntanos tu solicitud</label><textarea id="pq-mensaje" name="mensaje" rows="6" maxlength="4000"></textarea><span class="ps-err" data-err="mensaje"></span></div>
        {autoriza("Autorizo a COMERCIACOR S.A.S. a tratar estos datos para atender mi solicitud y responderme")}
        <button class="boton boton-azul" type="submit">Radicar mi solicitud</button>
      </form>
      <div class="ps-msg" role="status" aria-live="polite" hidden></div>
    </div>
    <div class="ps-info">
      <h2>¿Qué puedes radicar?</h2>
      <dl class="at-tipos">{"".join(f"<dt>{e(t)}</dt><dd>{e(d)}</dd>" for t, d in TIPOS_PQRS)}</dl>
      <p>Te damos un <strong>número de radicado</strong> y te respondemos en máximo <strong>15 días hábiles</strong> al correo que escribas. Con el radicado y tu cédula puedes <a href="#consultar">consultar el estado</a> cuando quieras.</p>
    </div>
  </div>
</section>

<section class="seccion at-fondo" id="garantia">
  <div class="contenedor ps-grid">
    <div class="ps-caja">
      <h2 class="at-titulo">Solicita la garantía de tu producto</h2>
      <form id="at-garantia" class="ps-form" novalidate>
        {datos_cliente("ga")}
        <div class="at-fila">{campo("ga-direccion", "direccion", "Dirección donde está el producto", extra='autocomplete="street-address" maxlength="300"')}
        {campo("ga-ciudad", "ciudad", "Ciudad o municipio", extra='autocomplete="address-level2" maxlength="80"')}</div>
        <div class="at-fila">{lista("ga-tipo", "tipo_producto", "Producto", TIPOS_PRODUCTO, "Selecciona")}{lista("ga-marca", "marca", "Marca", MARCAS_PRODUCTO, "Selecciona")}</div>
        <div class="at-fila">{campo("ga-ref", "referencia", "Referencia o modelo", extra='maxlength="120"', ayuda="Está en la etiqueta del producto.")}
        {campo("ga-fecha", "fecha_compra", "Fecha de compra", "date", req=False)}</div>
        <div class="ps-campo"><label for="ga-desc">¿Qué falla tiene el producto?</label><textarea id="ga-desc" name="descripcion" rows="5" maxlength="3000" placeholder="Cuéntanos qué pasa, desde cuándo y si hizo algún ruido u olor"></textarea><span class="ps-err" data-err="descripcion"></span></div>
        <div class="ps-campo"><label for="ga-etiqueta">Foto de la etiqueta con el serial <span class="opc">(opcional)</span></label><input id="ga-etiqueta" type="file" accept="image/*" data-fotos="etiqueta" data-max="1"><div class="at-fotos" data-lista="etiqueta"></div></div>
        <div class="ps-campo"><label for="ga-evid">Fotos de la falla <span class="opc">(opcional, hasta 3)</span></label><input id="ga-evid" type="file" accept="image/*" multiple data-fotos="evidencia" data-max="3"><div class="at-fotos" data-lista="evidencia"></div><span class="ps-err" data-err="fotos"></span></div>
        {autoriza("Autorizo a COMERCIACOR S.A.S. a tratar estos datos para gestionar la garantía con el fabricante y el servicio técnico")}
        <button class="boton boton-azul" type="submit">Solicitar garantía</button>
      </form>
      <div class="ps-msg" role="status" aria-live="polite" hidden></div>
    </div>
    <div class="ps-info">
      <h2>Antes de solicitarla</h2>
      <ol>
        <li>Ten a mano la <strong>referencia y el serial</strong>: están en la etiqueta del producto.</li>
        <li>No destapes ni intentes reparar el producto: la garantía la revisa el servicio técnico autorizado de la marca.</li>
        <li>Recibes un <strong>radicado</strong> y un asesor te contacta al celular para coordinar la revisión.</li>
      </ol>
      <p>Con el radicado y tu cédula puedes <a href="#consultar">consultar el estado</a> de tu garantía.</p>
      <p>Revisa qué cubre la garantía y cuándo no aplica en nuestra <a href="/politica-de-garantias-electrodomesticos/">política de garantías de electrodomésticos, tecnología y muebles</a>.</p>
    </div>
  </div>
</section>

<section class="seccion" id="servicio-tecnico">
  <div class="contenedor">
    <div class="intro">
      <h2>Servicio técnico</h2>
      <p>Si compraste tu producto en COMERCIACOR, <a href="#garantia">solicita la garantía aquí</a> y nosotros la gestionamos con la marca. También puedes consultar el servicio técnico autorizado en el sitio oficial de cada marca.</p>
    </div>
    <h3 class="at-sub">Electrodomésticos</h3>
    <div class="at-marcas">{marcas_servicio(SERVICIO_ELECTRO)}</div>
    <h3 class="at-sub">Motos</h3>
    <p class="at-nota">Las revisiones y la garantía de tu moto se hacen en los talleres autorizados de la marca, según el manual de garantía que recibiste con la moto. Consulta nuestra <a href="/politica-de-garantias-motos/">política de garantías de motos</a>.</p>
    <div class="at-marcas">{marcas_servicio(SERVICIO_MOTOS)}</div>
  </div>
</section>

<section class="seccion at-fondo" id="consultar">
  <div class="contenedor ps-grid">
    <div class="ps-caja">
      <h2 class="at-titulo">Consulta tu radicado</h2>
      <form id="at-consultar" class="ps-form" novalidate>
        <div class="at-fila">{campo("co-rad", "radicado", "Número de radicado", extra='autocomplete="off" maxlength="30" placeholder="PQRS-2027-00001 o G-123"')}
        {campo("co-ced", "cedula", "Número de cédula", extra='inputmode="numeric" autocomplete="off" maxlength="15"')}</div>
        <button class="boton boton-azul" type="submit">Consultar</button>
      </form>
      <div class="ps-msg" role="status" aria-live="polite" hidden></div>
      <div class="at-resultado" hidden></div>
    </div>
    <div class="ps-info">
      <h2>¿Necesitas ayuda ya?</h2>
      <p>Escríbenos por WhatsApp al <strong>{e(EMP["whatsapp_visible"])}</strong> y te atendemos.</p>
      {boton_wa("Hola, necesito ayuda con una solicitud.", "Escríbenos por WhatsApp")}
      <p style="margin-top:18px">¿Terminaste de pagar tu crédito? <a href="/paz-y-salvo/">Solicita tu paz y salvo</a>.</p>
    </div>
  </div>
</section>"""
rutas.append(pagina("/atencion-al-cliente/", "Atención al cliente: PQRS, garantías y servicio técnico | COMERCIACOR",
                    "Radica tu petición, queja o reclamo, solicita la garantía de tu producto y consulta el estado de tu solicitud con COMERCIACOR S.A.S.",
                    "atencion", cuerpo, '<script src="/assets/js/atencion.js" defer></script>'))

# ---------------- Medios de pago ----------------
LOGOS_TARJETAS = """<div class="mp-logos" role="list" aria-label="Franquicias aceptadas">
          <span class="mp-logo mp-visa" role="listitem"><img src="/assets/img/pagos/visa.svg" alt="Visa" width="96" height="44"></span>
          <span class="mp-logo" role="listitem"><img src="/assets/img/pagos/mastercard.svg" alt="Mastercard" width="70" height="44"></span>
          <span class="mp-logo mp-amex" role="listitem"><img src="/assets/img/pagos/amex.svg" alt="American Express" width="44" height="44"></span>
        </div>"""
LOGO_ADDI = """<div class="mp-logos"><span class="mp-logo mp-addi"><img src="/assets/img/pagos/addi.svg" alt="Addi" width="78" height="30"></span></div>"""
cuentas = "".join(f"""
      <div class="cuenta">
        <h3>{e(b["banco"])}</h3>
        <dl><dt>Tipo</dt><dd>{e(b["tipo"])}</dd><dt>Número</dt><dd>{e(b["numero"])}</dd><dt>Llave</dt><dd>{e(b["llave"])}</dd><dt>Titular</dt><dd>{e(EMP["nombre"])}</dd><dt>NIT</dt><dd>{e(EMP["nit"])}</dd></dl>
      </div>""" for b in datos["bancos"])
cuerpo = f"""
<section class="cabecera-pagina">
  <div class="contenedor">
    <p class="migas"><a href="/">Inicio</a> / Medios de pago</p>
    <h1>Medios de pago</h1>
    <p>Paga tu cuota por transferencia, consignación, tarjeta de crédito o cupo ADDI.</p>
  </div>
</section>
<section class="seccion">
  <div class="contenedor">
    <h2>Transferencias o consignaciones</h2>
    <div class="cuentas">{cuentas}
    </div>
    <div class="aviso">
      <p><strong>Envía tu soporte de pago</strong> o la captura de la transferencia por WhatsApp al {e(EMP["whatsapp_visible"])} y te enviamos tu recibo de pago.</p>
      {boton_wa("Hola, envío mi soporte de pago.", "Enviar soporte de pago")}
    </div>
  </div>
</section>
<section class="seccion" style="padding-top:0">
  <div class="contenedor">
    <div class="mp-grid">
      <article class="mp-caja" id="tarjetas">
        <h2>Tarjetas de crédito</h2>
        {LOGOS_TARJETAS}
        <p>Recibimos tarjetas de crédito <strong>Visa</strong>, <strong>Mastercard</strong> y <strong>American Express</strong>. Solicita por WhatsApp tu enlace de pago Wompi y paga desde tu celular.</p>
        {boton_wa("Hola, quiero pagar con tarjeta de crédito. ¿Me envían el enlace de pago Wompi?", "Solicitar enlace de pago")}
      </article>
      <article class="mp-caja" id="addi">
        <h2>ADDI</h2>
        {LOGO_ADDI}
        <p>Compra ahora y paga a cuotas con tu cupo <strong>ADDI</strong>. Si aún no lo tienes, lo solicitas en minutos con tu cédula y tu celular.</p>
        {boton_wa("Hola, quiero pagar con ADDI.", "Pagar con ADDI")}
      </article>
    </div>
  </div>
</section>"""
rutas.append(pagina("/medios-de-pago/", "Medios de pago | COMERCIACOR",
                    "Cuentas Bancolombia, Banco de Occidente y Davivienda de COMERCIACOR S.A.S., tarjetas de crédito Visa, Mastercard y American Express por Wompi, y cupo ADDI.",
                    "medios-de-pago", cuerpo))

# ---------------- Paz y salvo (el formulario habla con el CRM: crm.comerciacor.com) ----------------
cuerpo = f"""
<section class="cabecera-pagina">
  <div class="contenedor">
    <p class="migas"><a href="/">Inicio</a> / Paz y salvo</p>
    <h1>Solicita tu paz y salvo</h1>
    <p>Si ya terminaste de pagar tu crédito, solicita aquí el paz y salvo de tu obligación. Te llega a tu correo electrónico en minutos.</p>
  </div>
</section>
<section class="seccion">
  <div class="contenedor ps-grid">
    <div class="ps-caja">
      <form id="ps-form" class="ps-form" novalidate>
        <div class="ps-campo"><label for="ps-cedula">Número de cédula</label><input id="ps-cedula" name="cedula" inputmode="numeric" autocomplete="off" maxlength="15" required><span class="ps-err" data-err="cedula"></span></div>
        <div class="ps-campo"><label for="ps-nombre">Nombres y apellidos completos</label><input id="ps-nombre" name="nombre" autocomplete="name" maxlength="120" required><span class="ps-err" data-err="nombre"></span></div>
        <div class="ps-campo"><label for="ps-celular">Número de celular</label><input id="ps-celular" name="celular" type="tel" inputmode="numeric" autocomplete="tel" maxlength="13" placeholder="3001234567" required><span class="ps-ayuda">El que registraste en COMERCIACOR. Te enviaremos un código de confirmación por mensaje de texto.</span><span class="ps-err" data-err="celular"></span></div>
        <div class="ps-campo"><label for="ps-email">Correo electrónico</label><input id="ps-email" name="email" type="email" autocomplete="email" maxlength="120" required><span class="ps-ayuda">Aquí te enviaremos el paz y salvo.</span><span class="ps-err" data-err="email"></span></div>
        <label class="ps-check"><input type="checkbox" name="acepta"> <span>Autorizo a COMERCIACOR S.A.S. a tratar estos datos para verificar mi identidad y enviarme el paz y salvo, según su <a href="/politica-datos-personales/" target="_blank" rel="noopener">política de tratamiento de datos personales</a>.</span></label>
        <span class="ps-err" data-err="acepta"></span>
        <button class="boton boton-azul" type="submit">Enviar código a mi celular</button>
      </form>
      <form id="ps-codigo" class="ps-form" novalidate hidden>
        <p id="ps-codigo-txt"></p>
        <div class="ps-campo"><label for="ps-cod">Código de confirmación</label><input id="ps-cod" name="codigo" inputmode="numeric" autocomplete="one-time-code" maxlength="6" required></div>
        <button class="boton boton-azul" type="submit">Confirmar y recibir mi paz y salvo</button>
        <button class="ps-link" type="button" id="ps-volver">Corregir mis datos o pedir un código nuevo</button>
      </form>
      <div id="ps-msg" class="ps-msg" role="status" aria-live="polite" hidden></div>
    </div>
    <div class="ps-info">
      <h2>¿Cómo funciona?</h2>
      <ol>
        <li>Escribe tu cédula, nombres y apellidos, celular y correo.</li>
        <li>Te enviamos un código por mensaje de texto al celular que registraste en COMERCIACOR.</li>
        <li>Escribe el código y recibe tu paz y salvo en PDF en tu correo.</li>
      </ol>
      <p>El paz y salvo se expide <strong>una sola vez</strong> por cada obligación pagada en su totalidad. Guárdalo bien.</p>
      <p>¿Recibiste un paz y salvo de COMERCIACOR y quieres comprobar que es auténtico? <a href="/verificar-paz-y-salvo/">Verifícalo aquí</a> con el código que trae al pie.</p>
      <p>¿Tienes dudas o cambiaste de celular? Escríbenos y te ayudamos.</p>
      {boton_wa("Hola, necesito ayuda con mi paz y salvo.", "Escríbenos")}
    </div>
  </div>
</section>
<script src="/assets/js/paz-y-salvo.js" defer></script>"""
rutas.append(pagina("/paz-y-salvo/", "Solicita tu paz y salvo | COMERCIACOR",
                    "Solicita en línea el paz y salvo de tu crédito con COMERCIACOR S.A.S. y recíbelo en tu correo.",
                    "paz-y-salvo", cuerpo))

# ---------------- Verificar un paz y salvo (cualquier persona; consulta al CRM) ----------------
cuerpo = """
<section class="cabecera-pagina">
  <div class="contenedor">
    <p class="migas"><a href="/">Inicio</a> / <a href="/paz-y-salvo/">Paz y salvo</a> / Verificar</p>
    <h1>Verificar un paz y salvo</h1>
    <p>Compruebe que un paz y salvo fue expedido por COMERCIACOR S.A.S. Escriba el código de verificación que aparece al pie del documento.</p>
  </div>
</section>
<section class="seccion">
  <div class="contenedor ps-grid">
    <div class="ps-caja">
      <form id="vps-form" class="ps-form" novalidate>
        <div class="ps-campo"><label for="vps-codigo">Código de verificación</label><input id="vps-codigo" name="codigo" autocomplete="off" maxlength="20" placeholder="Ej. 73C09CC416" style="text-transform:uppercase" required></div>
        <button class="boton boton-azul" type="submit">Verificar</button>
      </form>
      <div id="vps-res" class="ps-msg" role="status" aria-live="polite" hidden></div>
    </div>
    <div class="ps-info">
      <h2>¿Qué se comprueba?</h2>
      <p>Si el código corresponde a un paz y salvo expedido por COMERCIACOR, verá su número, la fecha de expedición, la obligación y el titular. Compárelos con el documento que tiene en sus manos.</p>
      <p>Si el código no existe o los datos no coinciden, el documento no es válido. Ante cualquier duda comuníquese al 310 587 3423.</p>
      <p><a href="/paz-y-salvo/">¿Necesita su paz y salvo? Solicítelo aquí.</a></p>
    </div>
  </div>
</section>
<script src="/assets/js/verificar-paz-y-salvo.js" defer></script>"""
rutas.append(pagina("/verificar-paz-y-salvo/", "Verificar un paz y salvo | COMERCIACOR",
                    "Compruebe la autenticidad de un paz y salvo expedido por COMERCIACOR S.A.S. con su código de verificación.",
                    "paz-y-salvo", cuerpo))

# ---------------- Conócenos: quiénes somos, misión y visión ----------------
cuerpo = f"""
<section class="cabecera-pagina">
  <div class="contenedor">
    <p class="migas"><a href="/">Inicio</a> / Conócenos</p>
    <h1>Conócenos</h1>
    <p>Crédito para motocicletas, electrodomésticos y tecnología, con atención cercana en Córdoba.</p>
  </div>
</section>
<section class="seccion">
  <div class="contenedor conocenos">
    <div class="conocenos-texto">
      <p>Somos una empresa 100% colombiana, con sede en Cereté (Córdoba), dedicada a la venta a crédito de motocicletas, electrodomésticos y tecnología, comprometidos con brindar soluciones de financiación modernas, ágiles y accesibles a nuestros clientes.</p>
      <p>Desde nuestros inicios hemos trabajado con pasión para ofrecer un portafolio amplio y actualizado: motos de marcas reconocidas como {e(", ".join(m["nombre"] for m in datos["marcas_motos"][:-1]))} y {e(datos["marcas_motos"][-1]["nombre"])}, y electrodomésticos y tecnología de excelente calidad, con precios competitivos y acompañados siempre de una asesoría personalizada que garantice la mejor experiencia de compra.</p>
      <p>Atendemos a nuestros clientes en Montería, Cereté, San Pelayo, San Carlos, Cotorra y San Antero, en nuestra oficina de Cereté y por WhatsApp, para que cada vez más hogares de la región puedan acceder a productos de confianza.</p>
      <p>Creemos en el talento local y en el desarrollo de nuestro equipo humano, fomentando la capacitación constante, el crecimiento profesional y el compromiso con el servicio. Gracias a ello nos hemos consolidado como un aliado confiable para nuestros clientes y proveedores, aportando al progreso y bienestar de las familias cordobesas.</p>
    </div>
    <div class="mv-grid">
      <article class="mv-tarjeta">
        <h2>Misión</h2>
        <p>Facilitar a las familias de Córdoba el acceso a motocicletas, electrodomésticos y tecnología mediante créditos ágiles, cercanos y responsables, con productos de calidad, precios justos y una atención humana que acompaña al cliente desde la compra hasta el último pago.</p>
      </article>
      <article class="mv-tarjeta">
        <h2>Visión</h2>
        <p>En 2030 ser la empresa de crédito de consumo de mayor confianza en el departamento de Córdoba, reconocida por la calidad de su servicio, la agilidad de sus procesos y por llevar el crédito a más municipios de la región.</p>
      </article>
    </div>
    <div class="conocenos-cta">{boton_wa("Hola, quiero información sobre el crédito con COMERCIACOR.", "Escríbenos por WhatsApp")}</div>
  </div>
</section>"""
rutas.append(pagina("/conocenos/", "Conócenos: misión y visión | COMERCIACOR",
                    "COMERCIACOR S.A.S. es una empresa colombiana de Cereté, Córdoba, que vende a crédito motos, electrodomésticos y tecnología. Conoce nuestra misión y visión.",
                    "conocenos", cuerpo))

# ---------------- Preguntas frecuentes ----------------
# Las preguntas y respuestas están en fuente/preguntas-frecuentes.json (las respuestas admiten <a> y <strong>).
FAQ = json.loads((FUENTE / "preguntas-frecuentes.json").read_text(encoding="utf-8"))
def _texto_plano(h):
    import re as _re, html as _html
    return _html.unescape(_re.sub(r"<[^>]+>", "", h))
indice = "".join(f'<a href="#{e(sec["id"])}">{e(sec["titulo"])}</a>' for sec in FAQ["secciones"])
bloques = ""
for sec in FAQ["secciones"]:
    items = "".join(
        f'<details class="faq-item"><summary>{e(q["p"])}</summary><div class="faq-resp"><p>{q["r"]}</p></div></details>'
        for q in sec["preguntas"])
    bloques += f'<section class="faq-grupo" id="{e(sec["id"])}" aria-labelledby="{e(sec["id"])}-t"><h2 id="{e(sec["id"])}-t">{e(sec["titulo"])}</h2>{items}</section>'
ld_faq = {"@context": "https://schema.org", "@type": "FAQPage", "mainEntity": [
    {"@type": "Question", "name": q["p"], "acceptedAnswer": {"@type": "Answer", "text": _texto_plano(q["r"])}}
    for sec in FAQ["secciones"] for q in sec["preguntas"]]}
cuerpo = f"""
<section class="cabecera-pagina">
  <div class="contenedor">
    <p class="migas"><a href="/">Inicio</a> / Preguntas frecuentes</p>
    <h1>Preguntas frecuentes</h1>
    <p>Lo que más nos preguntan sobre el crédito de motos y electrodomésticos, los pagos, el paz y salvo y la atención al cliente.</p>
  </div>
</section>
<section class="seccion">
  <div class="contenedor faq">
    <nav class="faq-indice filtro-marcas" aria-label="Temas">{indice}</nav>
    {bloques}
    <div class="faq-cta">
      <p>¿No encontraste tu respuesta?</p>
      {boton_wa("Hola, tengo una pregunta sobre COMERCIACOR.", "Escríbenos por WhatsApp")}
    </div>
  </div>
</section>"""
rutas.append(pagina("/preguntas-frecuentes/", "Preguntas frecuentes | COMERCIACOR",
                    "Requisitos y plazos del crédito para motos y electrodomésticos, medios de pago, paz y salvo, garantías, horario y ubicación de COMERCIACOR en Cereté, Córdoba.",
                    "faq", cuerpo,
                    f'<script type="application/ld+json">{json.dumps(ld_faq, ensure_ascii=False)}</script>'))

# ---------------- Páginas legales ----------------
def md_a_html(texto):
    # Une líneas partidas a mitad de frase (empiezan en minúscula) con la anterior.
    lineas = []
    for l in texto.splitlines():
        l = l.strip()
        if not l:
            continue
        if lineas and re.match(r"^[a-záéíóúñ]", l) and not lineas[-1].startswith("## "):
            lineas[-1] += " " + l
        else:
            lineas.append(l)
    out, en_lista = [], False
    for i, l in enumerate(lineas):
        if l.startswith("## "):
            if en_lista: out.append("</ul>"); en_lista = False
            if i == 0:
                continue  # el primer título se usa como h1
            out.append(f"<h2>{e(l[3:])}</h2>")
        elif l.startswith("- "):
            if not en_lista: out.append("<ul>"); en_lista = True
            out.append(f"<li>{e(l[2:])}</li>")
        else:
            if en_lista: out.append("</ul>"); en_lista = False
            out.append(f"<p>{e(l)}</p>")
    if en_lista: out.append("</ul>")
    return "\n".join(out)

legales = [
    ("autorizacion-consulta", "Autorización de consulta en centrales de riesgo"),
    ("politica-de-privacidad", "Política de privacidad"),
    ("terminos-y-condiciones", "Términos y condiciones"),
    ("politica-datos-personales", "Política de datos personales"),
]
for slug, titulo in legales:
    contenido = md_a_html((FUENTE / "legal" / f"{slug}.md").read_text(encoding="utf-8"))
    cuerpo = f"""
<section class="cabecera-pagina">
  <div class="contenedor">
    <p class="migas"><a href="/">Inicio</a> / {e(titulo)}</p>
    <h1>{e(titulo)}</h1>
  </div>
</section>
<section class="seccion">
  <div class="contenedor legal">
{contenido}
  </div>
</section>"""
    rutas.append(pagina(f"/{slug}/", f"{titulo} | COMERCIACOR", f"{titulo} de COMERCIACOR S.A.S.", slug, cuerpo))

# ---------------- Política de garantías de electrodomésticos (markdown con ###, listas numeradas y negrillas) ----------------
def md_politica(texto):
    def linea(t):
        t = e(t, quote=False)
        t = re.sub(r"\*\*(.+?)\*\*", r"<strong>\1</strong>", t)
        return re.sub(r"(?<![/\w])comerciacor\.com/atencion-al-cliente/", '<a href="/atencion-al-cliente/">comerciacor.com/atencion-al-cliente/</a>', t)
    out, lista = [], None
    def cerrar():
        nonlocal lista
        if lista: out.append("</table></div>" if lista == "table" else f"</{lista}>"); lista = None
    for l in texto.splitlines():
        if not l.strip(): cerrar(); continue
        if l.startswith("|"):
            celdas = [c.strip() for c in l.strip().strip("|").split("|")]
            if all(re.fullmatch(r":?-+:?", c) for c in celdas): continue
            if lista != "table": cerrar(); out.append('<div class="tabla-legal"><table>'); lista = "table"; etiqueta = "th"
            else: etiqueta = "td"
            out.append("<tr>" + "".join(f"<{etiqueta}>{linea(c)}</{etiqueta}>" for c in celdas) + "</tr>"); continue
        m = re.match(r"(#{2,3}) (.*)", l)
        if m: cerrar(); n = len(m.group(1)); out.append(f"<h{n}>{linea(m.group(2))}</h{n}>"); continue
        m = re.match(r"(\d+\.|-) (.*)", l)
        if m:
            tipo = "ul" if m.group(1) == "-" else "ol"
            if lista != tipo: cerrar(); out.append(f"<{tipo}>"); lista = tipo
            out.append(f"<li>{linea(m.group(2))}</li>"); continue
        cerrar(); out.append(f"<p>{linea(l)}</p>")
    cerrar()
    return "\n".join(out)

POLITICAS_GARANTIA = [
    ("politica-de-garantias-electrodomesticos", "Política de garantías de electrodomésticos, tecnología y muebles",
     "Garantías, entregas, derecho de retracto, reversión del pago y devoluciones de electrodomésticos, tecnología y muebles en COMERCIACOR S.A.S. No aplica a motocicletas."),
    ("politica-de-garantias-motos", "Política de garantías de motocicletas",
     "Entrega, garantía por marca, revisiones obligatorias, exclusiones y derecho de retracto de las motocicletas nuevas compradas en COMERCIACOR S.A.S."),
]
for slug, titulo, descripcion in POLITICAS_GARANTIA:
    contenido = md_politica((FUENTE / "legal" / f"{slug}.md").read_text(encoding="utf-8"))
    rutas.append(pagina(f"/{slug}/", f"{titulo} | COMERCIACOR", descripcion, slug, f"""
<section class="cabecera-pagina">
  <div class="contenedor">
    <p class="migas"><a href="/">Inicio</a> / {e(titulo)}</p>
    <h1>{e(titulo)}</h1>
    <p>Última actualización: 2 de enero de 2027</p>
  </div>
</section>
<section class="seccion">
  <div class="contenedor legal">
{contenido}
  </div>
</section>"""))

# ---------------- Condiciones de la promoción ----------------
if PROMO.get("activa"):
    titulo = PROMO["titulo_pagina"]
    contenido = md_a_html((FUENTE / "promociones" / f"{PROMO['slug']}.md").read_text(encoding="utf-8"))
    cuerpo = f"""
<section class="cabecera-pagina">
  <div class="contenedor">
    <p class="migas"><a href="/">Inicio</a> / {e(titulo)}</p>
    <h1>{e(titulo)}</h1>
  </div>
</section>
<section class="seccion">
  <div class="contenedor legal">
{contenido}
    <div class="acciones">{boton_wa(PROMO["mensaje_wa"], PROMO["boton"])}</div>
  </div>
</section>"""
    rutas.append(pagina(f"/{PROMO['slug']}/", f"{titulo} | COMERCIACOR",
                        "Condiciones del obsequio navideño de COMERCIACOR para clientes que pagan puntual su cuota de diciembre de 2026.",
                        PROMO["slug"], cuerpo))

# ---------------- 404 ----------------
pagina("/404/", "Página no encontrada | COMERCIACOR", "La página que buscas no existe.", "", f"""
<section class="vacio">
  <div class="contenedor">
    <h1>Esta página no existe</h1>
    <p>Puede que el enlace esté desactualizado. Vuelve al inicio o escríbenos y te ayudamos.</p>
    <div class="acciones" style="justify-content:center"><a class="boton boton-linea" href="/">Ir al inicio</a>{boton_wa("Hola, necesito ayuda.", "Escríbenos")}</div>
  </div>
</section>""")
(SITIO / "404.html").write_text((SITIO / "404" / "index.html").read_text(encoding="utf-8"), encoding="utf-8")
(SITIO / "404" / "index.html").unlink()
(SITIO / "404").rmdir()

# ---------------- sitemap y robots ----------------
hoy = date.today().isoformat()
urls = "".join(f"<url><loc>{DOMINIO}{r}</loc><lastmod>{hoy}</lastmod></url>" for r in rutas)
(SITIO / "sitemap.xml").write_text(
    f'<?xml version="1.0" encoding="UTF-8"?>\n<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">{urls}</urlset>\n', encoding="utf-8")
(SITIO / "robots.txt").write_text(f"User-agent: *\nAllow: /\n\nSitemap: {DOMINIO}/sitemap.xml\n", encoding="utf-8")

print(f"Listo: {len(rutas)} páginas generadas en {SITIO}")
