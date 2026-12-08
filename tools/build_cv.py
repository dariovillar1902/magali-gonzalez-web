"""Genera las páginas /cv/ y los PDF del CV (ES y EN) desde una sola fuente.

La fuente es el contenido de index.html y en/index.html. De ahí salen:
  - cv/index.html y en/cv/index.html (página de CV)
  - Magali_Gonzalez_Giacinto_CV_ES.pdf y Magali_Gonzalez_Giacinto_CV_EN.pdf

Uso (desde la raíz del repo):  python tools/build_cv.py
Requiere: pip install reportlab
"""
import re
from pathlib import Path

from reportlab.lib.colors import HexColor
from reportlab.lib.enums import TA_CENTER
from reportlab.lib.pagesizes import A4
from reportlab.lib.styles import ParagraphStyle
from reportlab.lib.units import mm
from reportlab.pdfbase.pdfdoc import PDFString
from reportlab.platypus import HRFlowable, KeepTogether, Paragraph, SimpleDocTemplate, Spacer

ROOT = Path(__file__).resolve().parent.parent
FULL_NAME = "Magalí Ayelén González Giacinto"
EMAIL = "magaliggiacinto@gmail.com"
PHONE = "+54 11 6703 3466"  # solo en el PDF, como en el CV original; borrar para quitarlo
LINKEDIN = "linkedin.com/in/magaligonzalezg"

MONTHS = {
    "es": {"enero": 1, "febrero": 2, "marzo": 3, "abril": 4, "mayo": 5, "junio": 6, "julio": 7,
           "agosto": 8, "septiembre": 9, "octubre": 10, "noviembre": 11, "diciembre": 12},
    "en": {"january": 1, "february": 2, "march": 3, "april": 4, "may": 5, "june": 6, "july": 7,
           "august": 8, "september": 9, "october": 10, "november": 11, "december": 12},
}

TEXT = {
    "es": dict(
        src=[ROOT / "index.html", ROOT / "experiencia" / "index.html", ROOT / "educacion" / "index.html",
             ROOT / "habilidades" / "index.html"],
        page=ROOT / "cv" / "index.html", pdf="Magali_Gonzalez_Giacinto_CV_ES.pdf",
        home="/", other="/en/cv/", other_label="English", other_lang="en", nav_label="Secciones",
        nav=(("/", "Sobre mí"), ("/experiencia/", "Experiencia"), ("/educacion/", "Educación"),
             ("/habilidades/", "Habilidades"), ("/contacto/", "Contacto")),
        title="CV | Magalí González Giacinto", skip="Ir al contenido", lang_tag="es-AR",
        desc="Currículum de Magalí González Giacinto: análisis de datos, reporting y automatización de procesos. Descargalo en PDF.",
        role="Licenciada en Administración | Análisis de Datos · Reporting · Automatización · Transformación Digital",
        sections=("Perfil profesional", "Experiencia laboral", "Educación", "Habilidades", "Certificaciones e idiomas"),
        ids=("perfil", "experiencia", "educacion", "habilidades", "certificaciones"),
        dl="Descargar CV en PDF", pr="Imprimir", dark="Modo oscuro", light="Modo claro",
        subject="Currículum vitae",
    ),
    "en": dict(
        src=[ROOT / "en" / "index.html", ROOT / "en" / "experience" / "index.html",
             ROOT / "en" / "education" / "index.html", ROOT / "en" / "skills" / "index.html"],
        page=ROOT / "en" / "cv" / "index.html", pdf="Magali_Gonzalez_Giacinto_CV_EN.pdf",
        home="/en/", other="/cv/", other_label="Español", other_lang="es", nav_label="Sections",
        nav=(("/en/", "About me"), ("/en/experience/", "Experience"), ("/en/education/", "Education"),
             ("/en/skills/", "Skills"), ("/en/contact/", "Contact")),
        title="CV | Magalí González Giacinto", skip="Skip to content", lang_tag="en-US",
        desc="Résumé of Magalí González Giacinto: data analysis, reporting and process automation. Download it as a PDF.",
        role="Business Administration Graduate | Data Analysis · Reporting · Automation · Digital Transformation",
        sections=("Professional profile", "Work experience", "Education", "Skills", "Certifications and languages"),
        ids=("profile", "experience", "education", "skills", "certifications"),
        dl="Download CV (PDF)", pr="Print", dark="Dark mode", light="Light mode",
        subject="Curriculum vitae",
    ),
}


# ── Lectura del contenido ──────────────────────────────────────────────────
def numeric_dates(text, lang):
    months = MONTHS[lang]

    def repl(match):
        return f"{months[match.group(1).lower()]:02d}/{match.group(2)}"

    return re.sub(r"\b([A-Za-zñé]+) (\d{4})\b", lambda m: repl(m) if m.group(1).lower() in months else m.group(0), text)


def sentences(text):
    """Divide el párrafo de un puesto en oraciones: cada una es una viñeta del CV."""
    return [part.strip() for part in re.split(r"(?<=\.)\s+(?=[A-ZÁÉÍÓÚÑ“])", text.strip()) if part.strip()]


def parse(lang):
    # El contenido vive en varias páginas (inicio, experiencia, educación, habilidades);
    # se leen en ese orden como un solo documento.
    html = "\n".join(path.read_text(encoding="utf-8") for path in TEXT[lang]["src"])
    about = re.search(r'<p class="about">(.*?)</p>', html, re.S).group(1)

    jobs = []
    for art in re.findall(r'<article class="job">(.*?)</article>', html, re.S):
        job = {
            "company": re.search(r"<h3>(.*?)</h3>", art).group(1),
            "place": re.search(r'<span class="place">(.*?)</span>', art).group(1),
            "blocks": [],
        }
        for kind, body in re.findall(r'(<div class="position">|<p class="job-desc">)(.*?)(?:</div>|</p>)', art, re.S):
            if kind.startswith("<div"):
                role = re.search(r"<strong>(.*?)</strong>", body).group(1)
                dates = numeric_dates(re.search(r'<span class="dates">(.*?)</span>', body).group(1), lang)
                job["blocks"].append(("role", role, dates))
            else:
                job["blocks"].append(("bullets", sentences(body)))
        jobs.append(job)

    edu_block = html[html.index('<div class="grid">'):html.index("</section>", html.index('<div class="grid">'))]
    education = [(t, p) for t, p in re.findall(r"<h3>(.*?)</h3>\s*<p>(.*?)</p>", edu_block, re.S)]

    skills_html = html[html.index('<div class="skill-group">'):html.index('<div class="grid">', html.index('<div class="skill-group">'))]
    skills = []
    for group in re.findall(r'<div class="skill-group">(.*?)</div>\s*(?=<div class="skill-group">|$)', skills_html, re.S):
        note = re.search(r'<p class="note">(.*?)</p>', group)
        skills.append({
            "label": re.search(r"<h3>(.*?)</h3>", group).group(1),
            "items": re.findall(r"<li>(.*?)</li>", group, re.S),
            "note": note.group(1) if note else None,
        })

    last_grid = html[html.rindex('<div class="grid">'):html.index("</section>", html.rindex('<div class="grid">'))]
    extras = []
    for card in re.findall(r'<div class="card">(.*?)</div>', last_grid, re.S):
        extras.append((re.search(r"<h3>(.*?)</h3>", card).group(1), re.findall(r"<p>(.*?)</p>", card, re.S)))

    return dict(about=about, jobs=jobs, education=education, skills=skills, extras=extras)


# ── Página HTML ────────────────────────────────────────────────────────────
def render_page(lang, data):
    t = TEXT[lang]
    ids = t["ids"]
    jobs_html = []
    for job in data["jobs"]:
        parts = [f'      <article class="job">\n        <div class="job-head">\n          <h3>{job["company"]}</h3>\n          <span class="place">{job["place"]}</span>\n        </div>']
        for block in job["blocks"]:
            if block[0] == "role":
                parts.append(f'        <div class="position">\n          <strong>{block[1]}</strong>\n          <span class="dates">{block[2]}</span>\n        </div>')
            else:
                items = "\n".join(f"          <li>{li}</li>" for li in block[1])
                parts.append(f"        <ul>\n{items}\n        </ul>")
        parts.append("      </article>")
        jobs_html.append("\n".join(parts))

    edu_html = "\n".join(
        f'        <div class="card">\n          <h3>{title}</h3>\n          <p>{place}</p>\n        </div>' for title, place in data["education"])

    skills_html = []
    for group in data["skills"]:
        chips = "\n".join(f"          <li>{item}</li>" for item in group["items"])
        note = f'\n        <p class="note">{group["note"]}</p>' if group["note"] else ""
        skills_html.append(f'      <div class="skill-group">\n        <h3>{group["label"]}</h3>\n        <ul class="chips">\n{chips}\n        </ul>{note}\n      </div>')

    extras_html = "\n".join(
        f'        <div class="card">\n          <h3>{title}</h3>\n' + "\n".join(f"          <p>{p}</p>" for p in paras) + "\n        </div>"
        for title, paras in data["extras"])

    other = t["other_lang"]
    nav_links = "\n".join(f'        <a href="{href}">{label}</a>' for href, label in t["nav"])
    return f'''<!DOCTYPE html>
<html lang="{lang}">
<head>
  <meta charset="utf-8">
  <meta name="viewport" content="width=device-width, initial-scale=1">
  <title>{t["title"]}</title>
  <meta name="description" content="{t["desc"]}">
  <meta name="theme-color" content="#210124">
  <link rel="alternate" hreflang="{other}" href="{t["other"]}">
  <link rel="icon" href="/favicon.svg" type="image/svg+xml">
  <link rel="preconnect" href="https://fonts.googleapis.com">
  <link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>
  <link href="https://fonts.googleapis.com/css2?family=Montserrat:wght@400;500;600;700;800;900&display=swap" rel="stylesheet">
  <link rel="stylesheet" href="/styles.css">
  <script>
    (function () {{
      var theme = null;
      try {{ theme = localStorage.getItem("theme"); }} catch (e) {{}}
      if (theme !== "dark" && theme !== "light") {{
        theme = window.matchMedia && window.matchMedia("(prefers-color-scheme: dark)").matches ? "dark" : "light";
      }}
      document.documentElement.setAttribute("data-theme", theme);
    }})();
  </script>
</head>
<body class="cv-page">
  <a class="skip" href="#content">{t["skip"]}</a>

  <header class="site-header">
    <div class="header-inner">
      <a class="brand" href="{t["home"]}">Magalí González</a>
      <nav class="nav" aria-label="{t["nav_label"]}">
{nav_links}
        <a href="{t["home"]}cv/" aria-current="page">CV</a>
      </nav>
      <div class="tools">
        <a class="tool" href="{t["other"]}" hreflang="{other}" lang="{other}">{t["other_label"]}</a>
        <button class="tool" id="theme-toggle" type="button" aria-pressed="false" data-label-dark="{t["dark"]}" data-label-light="{t["light"]}">{t["dark"]}</button>
      </div>
    </div>
  </header>

  <main id="content" class="cv">
    <div class="cv-head">
      <h1>{FULL_NAME}</h1>
      <p class="cv-role">{t["role"]}</p>
      <p class="cv-contact">Buenos Aires, Argentina &nbsp;|&nbsp; <a href="mailto:{EMAIL}">{EMAIL}</a> &nbsp;|&nbsp; <a href="https://www.{LINKEDIN}" target="_blank" rel="noopener noreferrer">{LINKEDIN}</a></p>
      <div class="cta cv-actions">
        <a class="btn btn-primary" href="/{t["pdf"]}" download>{t["dl"]}</a>
        <button class="btn btn-ghost" type="button" id="print-cv">{t["pr"]}</button>
      </div>
    </div>

    <section id="{ids[0]}">
      <h2>{t["sections"][0]}</h2>
      <p class="about">{data["about"]}</p>
    </section>

    <section id="{ids[1]}">
      <h2>{t["sections"][1]}</h2>

{chr(10).join(jobs_html)}
    </section>

    <section id="{ids[2]}">
      <h2>{t["sections"][2]}</h2>
      <div class="grid">
{edu_html}
      </div>
    </section>

    <section id="{ids[3]}">
      <h2>{t["sections"][3]}</h2>

{chr(10).join(skills_html)}
    </section>

    <section id="{ids[4]}">
      <h2>{t["sections"][4]}</h2>
      <div class="grid">
{extras_html}
      </div>
    </section>
  </main>

  <footer>© 2026 {FULL_NAME} · Buenos Aires, Argentina</footer>

  <script src="/script.js"></script>
</body>
</html>
'''


# ── PDF ────────────────────────────────────────────────────────────────────
ACCENT_HEX = "#4f53b8"         # lila de la paleta (#7d80da) oscurecido para imprimir
INK = HexColor("#210124")
MUTED = HexColor("#5c4a5f")
ACCENT = HexColor(ACCENT_HEX)
ACCENT_SOFT = HexColor("#cfd0f2")


def pdf_markup(text):
    """El contenido ya viene escapado (&amp;); traducimos <strong> a <b> y quitamos
    los enlaces del sitio (rutas relativas que no sirven en el PDF)."""
    text = re.sub(r"</?a\b[^>]*>", "", text)
    return text.replace("<strong>", "<b>").replace("</strong>", "</b>")


def build_pdf(lang, data):
    t = TEXT[lang]
    base = dict(fontName="Helvetica", fontSize=8.3, leading=10.1, textColor=INK)
    styles = {
        "name": ParagraphStyle("name", fontName="Helvetica-Bold", fontSize=20, leading=24, alignment=TA_CENTER, textColor=INK),
        "role": ParagraphStyle("role", fontName="Helvetica-Bold", fontSize=9.4, leading=12, alignment=TA_CENTER, textColor=ACCENT),
        "contact": ParagraphStyle("contact", **{**base, "fontSize": 8.2, "textColor": MUTED}, alignment=TA_CENTER),
        "section": ParagraphStyle("section", fontName="Helvetica-Bold", fontSize=9.6, leading=12, textColor=ACCENT, spaceBefore=6, spaceAfter=0),
        "body": ParagraphStyle("body", **base),
        "company": ParagraphStyle("company", **{**base, "fontName": "Helvetica-Bold", "fontSize": 8.9, "spaceBefore": 3}),
        "role_line": ParagraphStyle("role_line", **{**base, "spaceBefore": 1, "spaceAfter": 1}),
        "bullet": ParagraphStyle("bullet", **base, leftIndent=11, bulletIndent=2, spaceAfter=0.8),
        "line": ParagraphStyle("line", **{**base, "spaceAfter": 2}),
    }

    def link(url, label):
        return f'<a href="{url}" color="{ACCENT_HEX}">{label}</a>'

    contact = " | ".join([
        "Buenos Aires, Argentina",
        link(f"mailto:{EMAIL}", EMAIL),
        PHONE,
        link(f"https://www.{LINKEDIN}", LINKEDIN),
    ])

    def section(title):
        return [
            Paragraph(title.upper(), styles["section"]),
            HRFlowable(width="100%", thickness=0.8, color=ACCENT_SOFT, spaceBefore=1, spaceAfter=3),
        ]

    story = [
        Paragraph(FULL_NAME, styles["name"]),
        Paragraph(t["role"], styles["role"]),
        Spacer(1, 2),
        Paragraph(contact, styles["contact"]),
    ]

    story += section(t["sections"][0])
    story.append(Paragraph(data["about"], styles["body"]))

    story += section(t["sections"][1])
    for job in data["jobs"]:
        first = True
        for block in job["blocks"]:
            if block[0] == "role":
                role_line = Paragraph(f'<font color="{ACCENT_HEX}"><b>{block[1]}</b></font> | {block[2]}', styles["role_line"])
                if first:
                    story.append(KeepTogether([Paragraph(f'{job["company"]} | <font name="Helvetica" size="8.3">{job["place"]}</font>', styles["company"]), role_line]))
                    first = False
                else:
                    story.append(role_line)
            else:
                for li in block[1]:
                    story.append(Paragraph(li, styles["bullet"], bulletText="•"))

    story += section(t["sections"][2])
    for title, place in data["education"]:
        institution, _, period = place.partition(" · ")
        story.append(Paragraph(f"<b>{title}</b> — {institution} | {period}", styles["line"]))

    story += section(t["sections"][3])
    for group in data["skills"]:
        text = ", ".join(group["items"])
        if group["note"]:
            text += f" — {group['note']}"
        story.append(Paragraph(f'<font color="{ACCENT_HEX}"><b>{group["label"]}:</b></font> {text}', styles["line"]))

    story += section(t["sections"][4])
    for title, paras in data["extras"]:
        body = " | ".join(pdf_markup(p) for p in paras)
        story.append(Paragraph(f'<font color="{ACCENT_HEX}"><b>{title}:</b></font> {body}', styles["line"]))

    out = ROOT / t["pdf"]

    def on_page(canvas, doc):
        canvas._doc.Catalog.Lang = PDFString(t["lang_tag"])
        canvas.setViewerPreference("DisplayDocTitle", "true")

    doc = SimpleDocTemplate(
        str(out), pagesize=A4, leftMargin=14 * mm, rightMargin=14 * mm, topMargin=9 * mm, bottomMargin=9 * mm,
        title=f"{FULL_NAME} - CV", author=FULL_NAME, subject=t["subject"],
        keywords="Data Analysis, Reporting, Process Automation, Digital Transformation, Power BI, SQL, Excel VBA, SAP" if lang == "en"
        else "Análisis de datos, Reporting, Automatización de procesos, Transformación digital, Power BI, SQL, Excel VBA, SAP",
        creator="tools/build_cv.py",
    )
    doc.build(story, onFirstPage=on_page, onLaterPages=on_page)
    return out


def main():
    for lang in ("es", "en"):
        data = parse(lang)
        page = TEXT[lang]["page"]
        page.parent.mkdir(parents=True, exist_ok=True)
        page.write_text(render_page(lang, data), encoding="utf-8", newline="\n")
        pdf = build_pdf(lang, data)
        print(lang, page.relative_to(ROOT), pdf.name)


if __name__ == "__main__":
    main()
