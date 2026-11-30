"""Genera la página de un artículo con el formato propio.
Uso: python3 _build/articulo.py <texto.txt> <slug> [--destacado "frase exacta del texto"] [--antes N]
El .txt: línea 1 título, línea 2 "Autor: ...", línea 3 fecha, luego un párrafo por línea.
"""
import argparse, html, json, os, re

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
BASE = "https://fredymor.github.io/fredymor"
WA = "573057842072"
MESES = ["enero","febrero","marzo","abril","mayo","junio","julio","agosto","septiembre","octubre","noviembre","diciembre"]
BIO = ("Psicólogo de la Universidad Nacional de Colombia, especialista en Edumática y magíster en Asesoría Familiar "
       "de la Universidad de La Sabana. Docente orientador en el sector oficial; trabaja con enfoque sistémico la relación "
       "entre escuela, familia y aprendizaje. Cursa la maestría en Neuropsicología Clínica.")

ap = argparse.ArgumentParser()
ap.add_argument("txt"); ap.add_argument("slug")
ap.add_argument("--destacado", default=""); ap.add_argument("--antes", type=int, default=-1)
ap.add_argument("--seccion", default="Artículo de opinión")
ap.add_argument("--video", default="", help="ID de YouTube (Short o video)")
ap.add_argument("--video-fecha", default="")
a = ap.parse_args()

lines = [l.strip() for l in open(a.txt, encoding="utf-8-sig").read().replace("\r", "").split("\n") if l.strip()]
titulo, autor_l, fecha_l, parrafos = lines[0], lines[1], lines[2], lines[3:]
autor = re.sub(r"^Autor:\s*", "", autor_l).strip()
m = re.search(r"(\d{1,2}) de (\w+) de (\d{4})", fecha_l, re.I)
dia, mes, anio = int(m.group(1)), m.group(2).lower(), int(m.group(3))
iso = f"{anio}-{MESES.index(mes)+1:02d}-{dia:02d}"
fecha = f"{dia} de {mes} de {anio}"
palabras = sum(len(p.split()) for p in parrafos)
minutos = max(1, round(palabras / 220))

def titulo_html(t):
    # resalta la sigla IA dentro de una palabra (p. ej. "MolestIA")
    t = html.escape(t)
    return re.sub(r"([a-záéíóúñ])(IA)\b", r'\1<span class="ac">\2</span>', t)

url = f"{BASE}/articulos/{a.slug}/"
cita = f"{autor.split()[-2] if len(autor.split())>2 else autor.split()[-1]}"
apellidos = " ".join(autor.split()[-2:]); inicial = autor.split()[0][0]
cita_apa = f"{apellidos}, {inicial}. ({anio}, {dia} de {mes}). <i>{html.escape(titulo)}</i>. {url}"
desc = parrafos[0][:155].rsplit(" ", 1)[0] + "…"
wa_txt = f"{titulo}, artículo de {autor}: {url}" + (f" · Video: https://youtube.com/shorts/{a.video}" if a.video else "")

cuerpo = []
for i, p in enumerate(parrafos):
    if a.destacado and i == (a.antes if a.antes >= 0 else len(parrafos) - 1):
        cuerpo.append(f'<blockquote class="destacado">{html.escape(a.destacado)}</blockquote>')
    cls = ' class="primero"' if i == 0 else ""
    cuerpo.append(f"<p{cls}>{html.escape(p)}</p>")

ld = {"@context": "https://schema.org", "@type": "ScholarlyArticle", "headline": titulo, "datePublished": iso,
      "inLanguage": "es", "author": {"@type": "Person", "name": autor, "jobTitle": "Psicólogo", "url": f"{BASE}/"},
      "url": url, "wordCount": palabras, "image": f"{url}portada.jpg"}
video_html = ""
if a.video:
    yt = f"https://youtube.com/shorts/{a.video}"
    ld["video"] = {"@type": "VideoObject", "name": f"{titulo} · resumen en video", "description": desc,
                   "thumbnailUrl": f"https://i.ytimg.com/vi/{a.video}/hqdefault.jpg",
                   "uploadDate": a.video_fecha or iso, "embedUrl": f"https://www.youtube-nocookie.com/embed/{a.video}",
                   "contentUrl": yt}
    video_html = f"""    <figure class="video">
      <div class="video-etq">Resumen en video · menos de 1 minuto</div>
      <div class="video-marco"><iframe src="https://www.youtube-nocookie.com/embed/{a.video}?rel=0" title="{html.escape(titulo)} · resumen en video" loading="lazy" allow="accelerometer; encrypted-media; gyroscope; picture-in-picture; web-share" referrerpolicy="strict-origin-when-cross-origin" allowfullscreen></iframe></div>
      <figcaption>¿Prefieres verlo en YouTube? <a href="{yt}">Abrir el video</a> y suscríbete para el próximo artículo.</figcaption>
    </figure>"""

page = f"""<!doctype html>
<html lang="es">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1">
<title>{html.escape(titulo)} · {html.escape(autor)}</title>
<meta name="description" content="{html.escape(desc)}">
<meta name="author" content="{html.escape(autor)}">
<link rel="canonical" href="{url}">
<meta property="og:type" content="article">
<meta property="og:title" content="{html.escape(titulo)}">
<meta property="og:description" content="{html.escape(desc)}">
<meta property="og:url" content="{url}">
<meta property="og:image" content="{url}portada.jpg">
<meta property="og:image:width" content="1200"><meta property="og:image:height" content="630">
<meta property="article:published_time" content="{iso}">
<meta property="article:author" content="{html.escape(autor)}">
<meta name="twitter:card" content="summary_large_image">
<link rel="icon" href="../../favicon.ico">
<link rel="stylesheet" href="../assets/articulo.css">
<script type="application/ld+json">{json.dumps(ld, ensure_ascii=False)}</script>
</head>
<body>
<header class="cabecera"><div class="cabecera-in">
  <a class="sello" href="{BASE}/"><b>{html.escape(autor)}</b><span>Psicología · familia · aprendizaje</span></a>
  <span class="seccion">{html.escape(a.seccion)}</span>
</div></header>
<main class="hoja">
  <article>
    <h1 class="titulo">{titulo_html(titulo)}</h1>
    <div class="filete"></div>
    <div class="autoria"><strong>{html.escape(autor)}</strong>Psicólogo · Magíster en Asesoría Familiar</div>
    <div class="datos"><time datetime="{iso}">{fecha}</time><span>{minutos} min de lectura</span></div>
{video_html}
    <div class="cuerpo">
{chr(10).join(cuerpo)}
    </div>
  </article>
  <div class="herramientas">
    <a class="boton lleno" href="https://wa.me/?text={__import__('urllib.parse').parse.quote(wa_txt)}">Compartir por WhatsApp</a>
    <a class="boton" href="{a.slug}.pdf" download>Descargar PDF</a>
  </div>
  <section class="recuadro"><h2>Cómo citar este artículo</h2>{cita_apa}</section>
  <section class="autor"><img src="../../fredy-moreno.jpg" alt="{html.escape(autor)}"><div><b>{html.escape(autor)}</b><br>{BIO}</div></section>
</main>
<footer class="pie"><div class="pie-in"><span>© {anio} {html.escape(autor)}. Todos los derechos reservados.</span><a href="{BASE}/">fredymor.github.io/fredymor</a></div></footer>
</body>
</html>
"""
out = os.path.join(ROOT, "articulos", a.slug); os.makedirs(out, exist_ok=True)
open(os.path.join(out, "index.html"), "w", encoding="utf-8").write(page)

# tarjeta para la vista previa de WhatsApp (1200x630)
card = f"""<!doctype html><html><head><meta charset="utf-8"><link rel="stylesheet" href="../assets/articulo.css">
<style>body{{margin:0;width:1200px;height:630px;display:grid;grid-template-rows:118px 1fr 72px;background:#fff}}
.t{{background:var(--verde);border-bottom:5px solid var(--oro);color:#fff;font-family:var(--sans);display:flex;align-items:center;justify-content:space-between;padding:0 64px}}
.t b{{font-size:30px;font-weight:600}}.t span{{font-size:20px;letter-spacing:.16em;text-transform:uppercase;opacity:.8}}
.c{{padding:56px 64px 0}}.c h1{{font-family:var(--serif);font-weight:700;font-size:84px;line-height:1.05;margin:0;color:var(--verde-2)}}
.c h1 .ac{{color:var(--verde);font-style:italic;font-weight:600}}.f{{width:96px;height:5px;background:var(--oro);margin:30px 0 22px}}
.c p{{font-family:var(--sans);font-size:28px;color:var(--tinta-2);margin:0}}.b{{background:var(--verde);}}</style></head>
<body><div class="t"><b>{html.escape(autor)}</b><span>{html.escape(a.seccion)}</span></div>
<div class="c"><h1>{titulo_html(titulo)}</h1><div class="f"></div><p>Psicología · familia · aprendizaje · {fecha}</p></div><div class="b"></div></body></html>"""
open(os.path.join(out, "_portada.html"), "w", encoding="utf-8").write(card)
print(url)
