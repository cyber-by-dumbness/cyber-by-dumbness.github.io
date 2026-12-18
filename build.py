"""Construit le site Cyber by Dumbness (GitHub Pages) à partir des brouillons Markdown.

Usage : python build.py   -> réécrit index.html, episode-*/index.html et assets/.
Chaque épisode publié est déclaré dans EPISODES ; le rendu Markdown vient de ../cbd-articles/md2html.py.
"""
import html
import re
import shutil
import sys
from pathlib import Path

from PIL import Image

SITE = Path(__file__).resolve().parent
ART = SITE.parent / "cbd-articles"
EP1 = SITE.parent / "leurre-ollama" / "article"
sys.path.insert(0, str(ART))
import md2html  # noqa: E402

BASE_URL = "https://cyber-by-dumbness.github.io/"
# Preuve de propriété pour Google Search Console (méthode « balise HTML ») : la retirer fait perdre la propriété.
GOOGLE_VERIF = "-vX4qUPWQi64Y4fy_hWkexFi1D5S22NqbrvEehiGPpI"

# (dossier, fichier source, titre, date, résumé pour la page d'accueil et les aperçus de partage)
EPISODES = [
    ("episode-0", "ep0_bruce_almighty_draft.md", "Bruce Almighty", "18 December 2026",
     "Episode 0. How a Raspberry Pi with one gigabyte of RAM turned into a laptop full of traps for attackers, "
     "with the arguments along the way."),
]

EXTRA = """
.back{display:inline-block;margin-top:28px;font-size:15px;color:var(--dim)}
.list{list-style:none;padding:0;margin:30px 0}
.list li{border-top:1px solid var(--fine);padding:20px 0;max-width:66ch}
.list a{font-size:24px;font-weight:500;text-decoration:none}
.list span{display:block;color:var(--dim);font-size:14px;margin:2px 0 6px}
.list p{margin:0}
"""


def write(path, text):
    path.parent.mkdir(parents=True, exist_ok=True)
    tmp = path.with_suffix(path.suffix + ".tmp")
    tmp.write_text(text, encoding="utf-8")
    tmp.replace(path)


def assets():
    a = SITE / "assets"
    a.mkdir(exist_ok=True)
    shutil.copyfile(EP1 / "gif" / "otto.png", a / "otto.png")
    Image.open(EP1 / "gif" / "otto.png").resize((64, 64), Image.LANCZOS).save(a / "favicon.png", optimize=True)
    share = Image.open(EP1 / "logo" / "cbd_partage.png").convert("RGB").resize((600, 600), Image.LANCZOS)
    share.save(a / "share.jpg", quality=85, optimize=True)


def head(title, desc, url, depth):
    up = "../" * depth
    d = html.escape(desc)
    t = html.escape(title)
    return (f'<!DOCTYPE html>\n<html lang="en"><head><meta charset="utf-8">'
            f'<meta name="viewport" content="width=device-width,initial-scale=1">\n<title>{t}</title>\n'
            f'<meta name="description" content="{d}">\n'
            f'<link rel="canonical" href="{url}"><meta name="google-site-verification" content="{GOOGLE_VERIF}">\n'
            f'<meta property="og:title" content="{t}"><meta property="og:description" content="{d}">\n'
            f'<meta property="og:type" content="article"><meta property="og:url" content="{url}">\n'
            f'<meta property="og:image" content="{BASE_URL}assets/share.jpg"><meta name="twitter:card" content="summary">\n'
            f'<link rel="icon" href="{up}assets/favicon.png">\n'
            '<link rel="stylesheet" href="https://fonts.googleapis.com/css2?family=Geist:wght@400;500;600&family=Geist+Mono&display=swap">\n'
            f"<style>{md2html.ep1_style() + md2html.EXTRA + EXTRA}</style></head>\n<body><main>\n")


def top(depth):
    up = "../" * depth
    return (f'<div class="top"><a href="{up}"><img src="{up}assets/otto.png" width="64" height="64" '
            'alt="A cardboard box wearing a pilot\'s cap, with the letters CbD where its mouth should be"></a>'
            '<div><b>Cyber by Dumbness</b><span>by Otto, as himself</span></div></div>\n')


def episode(folder, src, title, date, desc):
    _, body = md2html.convert((ART / src).read_text(encoding="utf-8"))
    body = re.sub(r"<p><em>Cyber by Dumbness — by Otto, as himself</em></p>\n?", "", body)
    body = re.sub(r'<div class="todo">.*?</div>\n?', "", body, flags=re.S)
    assert 'class="todo"' not in body and "[CHRIS" not in body, f"{src} contient encore un passage à écrire"
    body = body.replace("<h1>", f'<h1>', 1)
    page = (head(f"{title} | Cyber by Dumbness", desc, f"{BASE_URL}{folder}/", 1) + top(1)
            + f'<small>{html.escape(date)}</small>\n' + body
            + '\n<a class="back" href="../">← All episodes</a>\n</main></body></html>\n')
    write(SITE / folder / "index.html", page)


def home():
    items = "".join(
        f'<li><a href="{f}/">{html.escape(t)}</a><span>{html.escape(d)}</span><p>{html.escape(s)}</p></li>'
        for f, _, t, d, s in reversed(EPISODES))
    page = (head("Cyber by Dumbness", "A home lab full of fake servers, and the robots that fall for them.", BASE_URL, 0)
            + top(0) + "<h1>Cyber by Dumbness</h1>\n"
            + '<p class="lead">A home lab full of fake servers, and the robots that fall for them.</p>\n'
            + f'<ul class="list">{items}</ul>\n</main></body></html>\n')
    write(SITE / "index.html", page)


def main():
    assets()
    for ep in EPISODES:
        episode(*ep)
    home()
    urls = [BASE_URL] + [f"{BASE_URL}{e[0]}/" for e in EPISODES]
    write(SITE / "sitemap.xml", '<?xml version="1.0" encoding="UTF-8"?>\n'
          '<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">\n'
          + "".join(f"  <url><loc>{u}</loc></url>\n" for u in urls) + "</urlset>\n")
    write(SITE / "robots.txt", f"User-agent: *\nAllow: /\nSitemap: {BASE_URL}sitemap.xml\n")
    (SITE / ".nojekyll").touch()
    print("ok:", ", ".join(e[0] for e in EPISODES))


if __name__ == "__main__":
    main()
