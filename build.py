"""Builds the pages from texts/<language>.json: python3 build.py

English keeps the addresses the app and the App Store point to: countries/ and countries/privacy.html.
Every other language is in countries/<language>/.
"""

import html
import json
from pathlib import Path

ROOT = Path(__file__).parent
SITE = "https://antonaliokhna.github.io/legal/countries/"
MAIL = "antonaliokhna.pub@gmail.com"
TEXTS = {path.stem: json.loads(path.read_text()) for path in sorted((ROOT / "texts").glob("*.json"))}
LANGUAGES = ["en"] + sorted((code for code in TEXTS if code != "en"), key=lambda code: TEXTS[code]["language"].casefold())


def address(code, page):
    return ("" if code == "en" else code + "/") + page


def paragraphs(texts):
    return "\n".join(f"    <p>{html.escape(text, quote=False)}</p>" for text in texts)


def mail_link():
    return f'    <p><a href="mailto:{MAIL}"><bdi>{MAIL}</bdi></a></p>'


def section(title, body):
    return f"  <section>\n    <h2>{html.escape(title, quote=False)}</h2>\n{body}\n  </section>"


def privacy_body(text):
    parts = [f'  <p class="lead">{text["lead"]}</p>\n  <p>{text["intro"]}</p>']
    for title, texts in text["policy_sections"]:
        body = paragraphs(texts)
        if title == text["policy_sections"][-1][0]:
            body += "\n" + mail_link()
        parts.append(section(title, body))
    if text["translation"]:
        parts.append(f'  <section>\n    <p class="quiet">{text["translation"]}</p>\n  </section>')
    return "\n\n".join(parts)


def support_body(text):
    parts = [f'  <p>{text["help_intro"]}</p>\n{mail_link()}']
    parts += [section(question, paragraphs([answer])) for question, answer in text["questions"]]
    return "\n\n".join(parts)


def page(code, name):
    text = TEXTS[code]
    is_policy = name == "privacy.html"
    up = "" if code == "en" else "../"
    title = text["policy"] if is_policy else text["help_title"]
    note = text["date"] if is_policy else text["support"]
    other = (text["support"], "./") if is_policy else (text["policy"], "privacy.html")
    alternates = "\n".join(
        f'  <link rel="alternate" hreflang="{item}" href="{SITE}{address(item, name if is_policy else "")}">' for item in LANGUAGES
    )
    links = "\n".join(
        f'      <a href="{up}{address(item, name if is_policy else "") or "./"}" lang="{item}" hreflang="{item}"'
        + (' aria-current="page"' if item == code else "")
        + f'>{TEXTS[item]["language"]}</a>'
        for item in LANGUAGES
    )
    head = html.escape(f'{title if is_policy else text["support"]} · {text["app"]}')
    return f"""<!DOCTYPE html>
<html lang="{code}" dir="{text["direction"]}">
<head>
  <meta charset="utf-8">
  <meta name="viewport" content="width=device-width, initial-scale=1, viewport-fit=cover">
  <title>{head}</title>
  <meta name="description" content="{html.escape(text["lead"] if is_policy else text["help_intro"])}">
  <link rel="icon" href="{up}../icon.svg">
  <link rel="stylesheet" href="{up}../style.css">
{alternates}
</head>
<body>
  <header>
    <img src="{up}../icon.svg" alt="" width="72" height="72">
    <p class="quiet">{html.escape(text["app"])}</p>
    <h1>{html.escape(title)}</h1>
    <p class="quiet">{html.escape(note)}</p>
  </header>

{privacy_body(text) if is_policy else support_body(text)}

  <footer>
    <a href="{other[1]}">{html.escape(other[0])}</a>
    <details>
      <summary>{html.escape(text["languages"])}</summary>
      <div class="languages">
{links}
      </div>
    </details>
  </footer>
</body>
</html>
"""


for code in LANGUAGES:
    folder = ROOT / "countries" / ("" if code == "en" else code)
    folder.mkdir(exist_ok=True)
    for name in ("index.html", "privacy.html"):
        (folder / name).write_text(page(code, name))
print(len(LANGUAGES), "languages")
