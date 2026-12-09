#!/usr/bin/env python3
"""Arma ../index.html: la guía de Haberes con la calculadora de liquidación final integrada."""
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent
SRC = ROOT / "src"
CALC = Path(sys.argv[1]) if len(sys.argv) > 1 else ROOT / "calculadora_original.html"
OUT = ROOT.parent / "index.html"  # el archivo que publica GitHub Pages


# ---------- CSS de la calculadora: se limita a #calc ----------
def blocks(css):
    """Divide en (preludio, cuerpo) los bloques de primer nivel."""
    out, i, n = [], 0, len(css)
    while i < n:
        j = css.find("{", i)
        if j < 0:
            break
        depth, k = 1, j + 1
        while k < n and depth:
            if css[k] == "{":
                depth += 1
            elif css[k] == "}":
                depth -= 1
            k += 1
        out.append((css[i:j].strip(), css[j + 1:k - 1]))
        i = k
    return out


def split_commas(sel):
    parts, depth, cur = [], 0, ""
    for ch in sel:
        if ch == "(":
            depth += 1
        elif ch == ")":
            depth -= 1
        if ch == "," and depth == 0:
            parts.append(cur.strip())
            cur = ""
        else:
            cur += ch
    if cur.strip():
        parts.append(cur.strip())
    return parts


def scope(css, root="#calc"):
    out = []
    for prelude, body in blocks(css):
        if prelude.startswith("@media"):
            if "prefers-color-scheme" in prelude:
                continue
            out.append(prelude + "{" + scope(body, root) + "}")
        elif prelude.startswith("@"):
            out.append(prelude + "{" + body + "}")
        else:
            if prelude.startswith(":root[data-theme"):
                continue
            sels = []
            for s in split_commas(prelude):
                if s == ":root":
                    sels.append(root)
                elif s == "*":
                    sels.append(root + ", " + root + " *")
                elif s == "body" or s.startswith("body ") or s.startswith("body."):
                    sels.append(root + s[4:])
                else:
                    sels.append(root + " " + s)
            out.append(", ".join(sels) + "{" + body.strip() + "}")
    return "\n".join(out)


CALC_OVERRIDES = """
#calc{
  --desk:#0E1730; --paper:#1A2847; --receipt:#16223F; --field:#0F1830; --ink:#F4F6FB; --muted:#B0BAD3;
  --rule:#2E3F6B; --rule-strong:#3A4D7F; --sello:#8FB0FF; --sello-soft:#1E3266; --ok:#5FD6A8; --ok-soft:#15382F;
  --warn:#FFC98A; --warn-soft:#3B2C1F; --neg:#FF8A7A;
  --f-display:'Space Grotesk',system-ui,sans-serif; --f-body:Inter,system-ui,sans-serif; --f-mono:'IBM Plex Mono',ui-monospace,Menlo,monospace;
  background:transparent; color-scheme:dark;
}
#calc .wrap{max-width:1120px;padding-left:20px;padding-right:20px;padding-block:0 20px}
#calc header.top{margin-bottom:20px}
#calc .seg button[aria-pressed="true"]{background:#3D6BE0;color:#fff;box-shadow:none}
#calc .btn{min-height:44px}
#calc .limpiar{min-height:40px}
#calc .recibo{box-shadow:0 1px 0 var(--rule)}
#calc .bar{position:sticky;z-index:5;background:#3D6BE0;color:#fff;border-radius:12px 12px 0 0}
#calc .bar a{color:#fff}
#calc .bar > span{opacity:.9}
@media (min-width:1000px){
  #calc .wrap{padding-block:0 28px}
  #calc .res{top:76px;max-height:calc(100vh - 92px)}
}
"""


def main():
    calc = CALC.read_text(encoding="utf-8")
    styles = re.findall(r"<style>(.*?)</style>", calc, flags=re.S)
    calc_css = re.sub(r"/\*.*?\*/", "", styles[1], flags=re.S)
    body = calc[calc.index("<body>") + 6:calc.index("<script>")]
    scripts = re.findall(r"<script>(.*?)</script>", calc, flags=re.S)
    assert len(styles) == 2 and len(scripts) == 2, (len(styles), len(scripts))

    # la sección ya tiene su propio título: se quitan el rótulo de la materia y el h1 de la calculadora
    body, n1 = re.subn(r'\s*<div class="kicker">.*?</div>', "", body, count=1, flags=re.S)
    body, n2 = re.subn(r"\s*<h1>Liquidación final</h1>", "", body, count=1)
    assert n1 == 1 and n2 == 1, (n1, n2)
    old_lede = "La calculadora decide qué rubros van, los calcula con los criterios de la cátedra y muestra cada cuenta con su artículo de la LCT."
    assert old_lede in body
    body = body.replace(old_lede, "La calculadora decide qué rubros van y muestra cada cuenta con su artículo de la ley.")

    parts = [(SRC / f).read_text(encoding="utf-8") for f in
             ["01_top.html", "02_s1_s2.html", "03_s3_s4.html", "04_s5_s6.html", "05_s7_s8.html", "06_end.html"]]
    content = "\n".join(parts)
    assert content.count("<!--CALC_HTML-->") == 1
    content = content.replace("<!--CALC_HTML-->", body.strip())

    css = (SRC / "base.css").read_text(encoding="utf-8")
    css += "\n.vh{position:absolute;width:1px;height:1px;overflow:hidden;clip:rect(0 0 0 0);white-space:nowrap}\n"
    css += "\n/* calculadora de liquidación final */\n" + scope(calc_css) + CALC_OVERRIDES

    html = f"""<!DOCTYPE html>
<html lang="es">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>Haberes · Guía práctica para empleadores</title>
<meta name="description" content="Guía práctica para empleadores de Haberes Estudio Contable Profesional, actualizada con la Ley de Modernización Laboral. Incluye calculadora de liquidación final.">
<meta property="og:type" content="website">
<meta property="og:url" content="https://haberes-estudio.pages.dev/">
<meta property="og:site_name" content="Haberes · Estudio Contable Profesional">
<meta property="og:title" content="Haberes · Guía práctica para empleadores">
<meta property="og:description" content="Todo lo que necesitás saber antes y durante la relación laboral, actualizado con la Ley de Modernización Laboral.">
<meta property="og:image" content="https://haberes-estudio.pages.dev/vista-previa.png">
<meta property="og:image:width" content="1200">
<meta property="og:image:height" content="630">
<meta name="twitter:card" content="summary_large_image">
<link rel="preconnect" href="https://fonts.googleapis.com">
<link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>
<link rel="stylesheet" href="https://fonts.googleapis.com/css2?family=IBM+Plex+Mono:wght@400;500;600&family=Inter:wght@400;500;600;700&family=Space+Grotesk:wght@500;600;700&display=swap">
<style>
{css}
</style>
</head>
<body>
{content}
<script>{scripts[0]}</script>
<script>{scripts[1]}</script>
<script>
{(SRC / "app.js").read_text(encoding="utf-8")}
</script>
</body>
</html>
"""
    OUT.parent.mkdir(parents=True, exist_ok=True)
    OUT.write_text(html, encoding="utf-8")
    print("ok", OUT, len(html.encode("utf-8")), "bytes")


if __name__ == "__main__":
    main()
