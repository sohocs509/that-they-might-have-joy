#!/usr/bin/env python3
# SPDX-License-Identifier: GPL-3.0-or-later
# Copyright (C) 2026 David Brown
"""Build the book's website into build/site/ (published by GitHub Pages from the public repository).

  index.html    the landing page: cover, blurb, newsletter sign-up, buy link, license and contact
  404.html      page-not-found page
  privacy/      what the site and the email list collect
  sample.html   free sample, page 1 (site/sample.md): preface and introduction
  chapter-1.html  free sample, page 2 (site/chapter-1.md): the whole first chapter

The full text is not on the website. Settings come from site/site.conf (public copy) or book.conf
(private source). Needs python3 and pandoc 3.1 or later. Run from anywhere: python3 tools/site.py
"""
import html, pathlib, re, shutil, subprocess, sys, urllib.parse

ROOT = pathlib.Path(__file__).resolve().parent.parent
OUT = ROOT / "build" / "site"
REPO = "https://github.com/sohocs509/that-they-might-have-joy"
CONF = next(p for p in (ROOT / "site" / "site.conf", ROOT / "book.conf") if p.exists())


def conf(key):
    m = re.search(rf'^{key}="([^"]*)"', CONF.read_text(), re.M)
    return m[1] if m else ""


HEBREW = re.compile(r"[\u0590-\u05ff](?:[\u0590-\u05ff ]*[\u0590-\u05ff])?")


def md_to_html(md):
    return subprocess.run(["pandoc", "-f", "markdown+lists_without_preceding_blankline", "-t", "html"], input=md, text=True,
                          capture_output=True, check=True).stdout


def fill(name, values):
    page = (ROOT / "site" / name).read_text()
    left = set(re.findall(r"\{\{[A-Z]+\}\}", page)) - {"{{" + k + "}}" for k in values}
    if left:
        sys.exit(f"site/{name}: unfilled {sorted(left)}")
    for k, v in values.items():
        page = page.replace("{{" + k + "}}", v)
    (OUT / name).write_text(page)


def reading(md):
    """Sample markdown to HTML, with Hebrew tagged so it gets a Hebrew font (no dir: bidi orders it)."""
    return HEBREW.sub(lambda m: f'<span lang="he">{m[0]}</span>', md_to_html(md))


def main():
    if OUT.exists():
        shutil.rmtree(OUT)
    OUT.mkdir(parents=True)
    site = ROOT / "site"
    title, subtitle, author = conf("TITLE"), conf("SUBTITLE"), conf("AUTHOR")
    signup, buy, notify = conf("SIGNUP_URL"), conf("BUY_URL"), conf("NOTIFY_URL")
    for f in ("a.js", "style.css", "cover.jpg", "favicon.ico", "favicon-32.png", "apple-touch-icon.png", "robots.txt", "sitemap.xml"):
        shutil.copy(site / f, OUT / f)
    (OUT / ".nojekyll").write_text("")

    # The privacy page.
    priv = (site / "privacy.html").read_text()
    for k, v in {"TITLE": html.escape(title), "AUTHOR": html.escape(author)}.items():
        priv = priv.replace("{{" + k + "}}", v)
    (OUT / "privacy").mkdir()
    (OUT / "privacy" / "index.html").write_text(priv)

    nf = (site / "404.html").read_text()
    for k, v in {"TITLE": html.escape(title), "AUTHOR": html.escape(author)}.items():
        nf = nf.replace("{{" + k + "}}", v)
    (OUT / "404.html").write_text(nf)

    # The landing page.
    blurb = (site / "cover-blurb.md").read_text()
    strap = (site / "cover-strap.md").read_text().strip()
    # "Send to a friend": a mailto: link, so the visitor's own mail app opens with the message ready.
    # Nothing is sent to us and no address is collected; the visitor chooses who gets it.
    share_subject = "A few axioms a week, from That They Might Have Joy"
    share_body = ("I thought you might like this. It is a free weekly email: two or three axioms from the book "
                  "That They Might Have Joy, each with the verses it rests on.\n\n"
                  "Read a free sample or sign up here:\nhttps://ttmhj.com/\n")
    share = "mailto:?" + urllib.parse.urlencode({"subject": share_subject, "body": share_body}, quote_via=urllib.parse.quote)
    form = (f'<p><a class="button primary" href="{html.escape(signup)}">Get the weekly items by email</a></p>'
            '<p class="free">One confirmation email, then the weekly items. Unsubscribe any time. <a href="privacy/">Privacy</a>.</p>'
            f'<p class="free share"><a href="{html.escape(share)}">Send to a friend</a> (opens an email in your own mail app; we never see who you write to)</p>') if signup else \
           '<p class="free">The weekly newsletter starts soon.</p>'
    buybtn = (f'<a class="button" href="{html.escape(buy)}">Buy the book</a>' if buy else
              f'<a class="button" href="{html.escape(notify)}">Tell me when the book is ready</a>' if notify else
              '<span class="button disabled" aria-disabled="true">Book: coming soon</span>')
    fill("index.html", {"TITLE": html.escape(title), "SUBTITLE": html.escape(subtitle), "AUTHOR": html.escape(author),
                        "STRAP": md_to_html(strap), "BLURB": md_to_html(blurb), "SIGNUP": form, "BUY": buybtn,
                        "REPO": REPO})

    # The free sample: two pages.
    fill("sample.html", {"TITLE": html.escape(title), "SUBTITLE": html.escape(subtitle),
                         "BODY": reading((site / "sample.md").read_text())})
    body = reading((site / "chapter-1.md").read_text())
    contents = "".join(f'<li><a href="#{i}">{t}</a></li>' for i, t in re.findall(r'<h2 id="([^"]+)">(.*?)</h2>', body, re.S))
    fill("chapter-1.html", {"TITLE": html.escape(title), "BODY": body, "CONTENTS": contents,
                            "SIGNUP": form, "BUY": buybtn})
    print(f"→ {OUT.relative_to(ROOT)}/  (landing page + two-page sample)")


if __name__ == "__main__":
    main()
