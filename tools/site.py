#!/usr/bin/env python3
# SPDX-License-Identifier: GPL-3.0-or-later
# Copyright (C) 2026 David Brown
"""Build the book's website into build/site/ (published by GitHub Pages from the public repository).

  index.html    the landing page: cover, blurb, newsletter sign-up, buy link, license and contact
  404.html      page-not-found page
  privacy/      what the site and the email list collect
  sample.html   the free sample (site/sample.md): preface, introduction, first sections of chapter 1

The full text is not on the website. Settings come from site/site.conf (public copy) or book.conf
(private source). Needs python3 and pandoc 3.1 or later. Run from anywhere: python3 tools/site.py
"""
import html, pathlib, re, shutil, subprocess, sys

ROOT = pathlib.Path(__file__).resolve().parent.parent
OUT = ROOT / "build" / "site"
REPO = "https://github.com/sohocs509/that-they-might-have-joy"
CONF = next(p for p in (ROOT / "site" / "site.conf", ROOT / "book.conf") if p.exists())


def conf(key):
    m = re.search(rf'^{key}="([^"]*)"', CONF.read_text(), re.M)
    return m[1] if m else ""


def md_to_html(md):
    return subprocess.run(["pandoc", "-f", "markdown", "-t", "html"], input=md, text=True,
                          capture_output=True, check=True).stdout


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

    # The sample: one page.
    body = md_to_html((site / "sample.md").read_text())
    sample = (site / "sample.html").read_text()
    for k, v in {"TITLE": html.escape(title), "BODY": body}.items():
        sample = sample.replace("{{" + k + "}}", v)
    (OUT / "sample.html").write_text(sample)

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
    form = (f'<p><a class="button primary" href="{html.escape(signup)}">Get the weekly items by email</a></p>'
            '<p class="free">One confirmation email, then the weekly items. Unsubscribe any time. <a href="privacy/">Privacy</a>.</p>') if signup else \
           '<p class="free">The weekly newsletter starts soon.</p>'
    buybtn = (f'<a class="button" href="{html.escape(buy)}">Buy the book</a>' if buy else
              f'<a class="button" href="{html.escape(notify)}">Tell me when the book is ready</a>' if notify else
              '<span class="button disabled" aria-disabled="true">Book: coming soon</span>')
    page = (site / "index.html").read_text()
    for k, v in {"TITLE": html.escape(title), "SUBTITLE": html.escape(subtitle), "AUTHOR": html.escape(author),
                 "STRAP": md_to_html(strap), "BLURB": md_to_html(blurb), "SIGNUP": form, "BUY": buybtn,
                 "REPO": REPO}.items():
        page = page.replace("{{" + k + "}}", v)
    left = re.findall(r"\{\{[A-Z]+\}\}", page)
    if left:
        sys.exit(f"site/index.html: unfilled {left}")
    (OUT / "index.html").write_text(page)
    print(f"→ {OUT.relative_to(ROOT)}/  (landing page + sample)")


if __name__ == "__main__":
    main()
