#!/usr/bin/env python3
"""Build the site into docs/ from content/*.md and static/.

No dependencies beyond Python 3. Run:  python3 build.py
GitHub Pages serves the docs/ folder as-is.

Content format (content/NN-name.md):
  front matter between --- lines: slug, title, date (YYYY-MM-DD), category,
  tags (comma separated), cover (image path or old Wix image id)
  body: paragraphs separated by blank lines, "## Heading", "- list item",
  [link text](url), **bold**, raw HTML blocks (lines starting with "<"), and:
    @img <path or Wix id> | caption
    @video <path.mp4 or Wix video id> [resolution]
    @placeholder-video <poster image> | caption
"""
import html
import os
import re
import shutil
import sys
from datetime import date

ROOT = os.path.dirname(os.path.abspath(__file__))
CONTENT = os.path.join(ROOT, "content")
STATIC = os.path.join(ROOT, "static")

SITE_URL = "https://masondmitchell.com"
NAME = "Mason Mitchell"
TAGLINE = "Robotics engineer: motion planning, trajectory optimization and control"
EMAIL = "mason.mitchellzone@gmail.com"
LINKEDIN = "https://www.linkedin.com/in/mason-davis-mitchell/"
CATEGORIES = ["Research", "Coursework", "Independent Projects"]

# --preview builds a copy for viewing without the Wix images downloaded yet,
# with links that end in index.html.
PREVIEW = "--preview" in sys.argv
OUT = os.path.join(ROOT, "preview" if PREVIEW else "docs")


# ---------- helpers ----------

def parse(path):
    text = open(path, encoding="utf-8").read()
    meta, body = {}, text
    if text.startswith("---"):
        _, fm, body = text.split("---", 2)
        for line in fm.strip().splitlines():
            k, _, v = line.partition(":")
            meta[k.strip()] = v.strip()
    return meta, body.strip()


def is_wix(src):
    return "/" not in src


def wix_file(src):
    return src.replace("~mv2", "")


def img_src(src, prefix):
    if is_wix(src):
        return f"{prefix}images/wix/{wix_file(src)}"
    return prefix + src


def placeholder(label):
    return f'<div class="ph"><span>{html.escape(label)}</span></div>'


def image(src, prefix, alt="", cls=""):
    if PREVIEW and is_wix(src):
        return placeholder("Image from your current site (downloads with fetch-images.sh)")
    c = f' class="{cls}"' if cls else ""
    return f'<img{c} src="{img_src(src, prefix)}" alt="{html.escape(alt)}" loading="lazy">'


def inline(text, prefix):
    t = html.escape(text, quote=False)
    t = re.sub(r"\*\*(.+?)\*\*", r"<strong>\1</strong>", t)

    def link(m):
        label, url = m.group(1), m.group(2)
        if not re.match(r"^[a-z]+:", url) and not url.startswith("#"):
            url = prefix + url
        ext = ' target="_blank" rel="noopener"' if url.startswith("http") else ""
        return f'<a href="{url}"{ext}>{label}</a>'

    return re.sub(r"\[([^\]]+)\]\(([^)\s]+)\)", link, t)


def render_body(body, prefix):
    out = []
    for block in re.split(r"\n\s*\n", body):
        block = block.strip()
        if not block:
            continue
        if block.startswith("@img"):
            spec, _, cap = block[4:].partition("|")
            cap = cap.strip()
            fig = image(spec.strip(), prefix, alt=cap)
            capt = f"<figcaption>{inline(cap, prefix)}</figcaption>" if cap else ""
            out.append(f"<figure>{fig}{capt}</figure>")
        elif block.startswith("@placeholder-video"):
            spec, _, cap = block[len("@placeholder-video"):].partition("|")
            out.append(
                f'<figure class="video-soon"><div class="frame">'
                f'<img src="{img_src(spec.strip(), prefix)}" alt="" loading="lazy">'
                f'<span class="badge">Video coming soon</span></div>'
                f"<figcaption>{inline(cap.strip(), prefix)}</figcaption></figure>")
        elif block.startswith("@video"):
            parts = block.split()
            vid = parts[1]
            if PREVIEW and is_wix(vid):
                out.append(f"<figure>{placeholder('Video from your current site (downloads with fetch-images.sh)')}</figure>")
            else:
                src = prefix + (vid if not is_wix(vid) else f"videos/{vid}.mp4")
                out.append(f'<figure><video controls preload="metadata" playsinline src="{src}"></video></figure>')
        elif block.startswith("##"):
            out.append(f"<h2>{inline(block.lstrip('#').strip(), prefix)}</h2>")
        elif block.startswith("<"):
            out.append(block)
        elif all(l.startswith("- ") for l in block.splitlines()):
            items = "".join(f"<li>{inline(l[2:], prefix)}</li>" for l in block.splitlines())
            out.append(f"<ul>{items}</ul>")
        else:
            out.append(f"<p>{inline(' '.join(block.splitlines()), prefix)}</p>")
    return "\n".join(out)


def href(path, prefix):
    """Link to a site directory like '' (home), 'about/', 'post/x/'."""
    if PREVIEW:
        return prefix + path + "index.html"
    return prefix + path if (prefix + path) else "./"


def nice_date(d):
    y, m, _ = (int(x) for x in d.split("-"))
    return date(y, m, 1).strftime("%B %Y")


def page(title, body, prefix, active="", desc=TAGLINE, path=""):
    cur = ' aria-current="page"'
    nav = "".join(
        f'<a href="{href(p, prefix)}"{cur if active == n else ""}>{n}</a>'
        for n, p in [("Home", ""), ("Projects", "projects/"), ("About", "about/")])
    full = title if title == NAME else f"{title} | {NAME}"
    extra = '<meta name="claude:search" content="Mason Mitchell portfolio site preview">' if PREVIEW else ""
    return f"""<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>{html.escape(full)}</title>
<meta name="description" content="{html.escape(desc)}">
<meta property="og:title" content="{html.escape(full)}">
<meta property="og:description" content="{html.escape(desc)}">
<meta property="og:url" content="{SITE_URL}/{path}">
<link rel="canonical" href="{SITE_URL}/{path}">
<link rel="icon" href="{prefix}favicon.svg" type="image/svg+xml">
<link rel="stylesheet" href="{prefix}css/style.css">
{extra}
</head>
<body>
<header class="site"><div class="wrap">
<a class="brand" href="{href('', prefix)}">{NAME}</a>
<nav>{nav}</nav>
</div></header>
<main class="wrap">
{body}
</main>
<footer class="site"><div class="wrap">
<span>&copy; {date.today().year} {NAME}</span>
<span><a href="mailto:{EMAIL}">Email</a> &middot; <a href="{LINKEDIN}" target="_blank" rel="noopener">LinkedIn</a></span>
</div></footer>
</body>
</html>
"""


def card(p, prefix):
    cover = p.get("cover") or ""
    pic = image(cover, prefix, alt="") if cover else placeholder(p["category"])
    return (f'<a class="card" data-cat="{html.escape(p["category"])}" href="{href("post/" + p["slug"] + "/", prefix)}">'
            f'<div class="thumb">{pic}</div>'
            f'<div class="card-body"><span class="kicker">{html.escape(p["category"])} &middot; {nice_date(p["date"])}</span>'
            f'<h3>{html.escape(p["title"])}</h3></div></a>')


def write(rel, text):
    path = os.path.join(OUT, rel)
    os.makedirs(os.path.dirname(path), exist_ok=True)
    open(path, "w", encoding="utf-8").write(text)


# ---------- build ----------

def main():
    os.makedirs(OUT, exist_ok=True)
    # copy static files (css, images, files, CNAME, .nojekyll)
    for dirpath, _, files in os.walk(STATIC):
        for f in files:
            src = os.path.join(dirpath, f)
            rel = os.path.relpath(src, STATIC)
            if PREVIEW and rel in ("CNAME",):
                continue
            dst = os.path.join(OUT, rel)
            os.makedirs(os.path.dirname(dst), exist_ok=True)
            shutil.copy2(src, dst)

    posts = []
    for f in sorted(os.listdir(CONTENT)):
        if f.endswith(".md") and f != "about.md":
            meta, body = parse(os.path.join(CONTENT, f))
            meta["body"] = body
            posts.append(meta)
    posts.sort(key=lambda p: p["date"], reverse=True)

    # post pages, kept at /post/<slug>/ so links to the old Wix site still work
    for i, p in enumerate(posts):
        pre = "../../"
        tags = "".join(f"<li>{html.escape(t.strip())}</li>" for t in p.get("tags", "").split(",") if t.strip())
        newer = posts[i - 1] if i > 0 else None
        older = posts[i + 1] if i + 1 < len(posts) else None
        pn = '<nav class="pager">'
        pn += (f'<a href="{href("post/" + newer["slug"] + "/", pre)}"><small>Newer</small>{html.escape(newer["title"])}</a>' if newer else "<span></span>")
        pn += (f'<a class="older" href="{href("post/" + older["slug"] + "/", pre)}"><small>Older</small>{html.escape(older["title"])}</a>' if older else "<span></span>")
        pn += "</nav>"
        first_para = re.sub(r"\[([^\]]+)\]\([^)]+\)", r"\1", p["body"].split("\n\n")[0])[:155]
        body = f"""<article class="post">
<a class="back" href="{href('projects/', pre)}">&larr; All projects</a>
<p class="kicker">{html.escape(p['category'])} &middot; {nice_date(p['date'])}</p>
<h1>{html.escape(p['title'])}</h1>
<ul class="tags">{tags}</ul>
<div class="prose">
{render_body(p['body'], pre)}
</div>
{pn}
</article>"""
        write(f"post/{p['slug']}/index.html",
              page(p["title"], body, pre, "Projects", desc=first_para, path=f"post/{p['slug']}/"))

    # projects page with category filter
    chips = '<button class="chip" aria-pressed="true" data-f="all">All</button>' + "".join(
        f'<button class="chip" aria-pressed="false" data-f="{c}">{c}</button>' for c in CATEGORIES)
    grid = "".join(card(p, "../") for p in posts)
    body = f"""<section class="page-head"><h1>Projects</h1>
<p>Research, coursework and independent projects in robotics, from soft-robot sensing to drone trajectory optimization.</p>
<div class="chips" role="group" aria-label="Filter by category">{chips}</div></section>
<section class="grid" id="grid">{grid}</section>
<script>
document.querySelectorAll('.chip').forEach(b=>b.addEventListener('click',()=>{{
  document.querySelectorAll('.chip').forEach(x=>x.setAttribute('aria-pressed',x===b));
  const f=b.dataset.f;
  document.querySelectorAll('#grid .card').forEach(c=>c.hidden=!(f==='all'||c.dataset.cat===f));
}}));
</script>"""
    write("projects/index.html", page("Projects", body, "../", "Projects", path="projects/"))

    # about page
    meta, about = parse(os.path.join(CONTENT, "about.md"))
    about = re.sub(r"<!--.*?-->", "", about, flags=re.S).strip()
    photo = image(meta["photo"], "../", alt="Mason Mitchell", cls="portrait") if meta.get("photo") else ""
    body = f"""<section class="about">
<div class="about-photo">{photo}</div>
<div class="prose"><h1>About me</h1>
{render_body(about, '../')}
<ul class="facts">
<li><strong>Education</strong> MSE in Robotics, University of Pennsylvania &middot; BS in Robotics Engineering, WPI (2023)</li>
<li><strong>Contact</strong> <a href="mailto:{EMAIL}">{EMAIL}</a> &middot; <a href="{LINKEDIN}" target="_blank" rel="noopener">LinkedIn</a></li>
</ul></div>
</section>"""
    write("about/index.html", page("About", body, "../", "About", path="about/"))

    # home page
    recent = "".join(card(p, "") for p in posts[:3])
    body = f"""<section class="hero">
<p class="kicker">Portfolio</p>
<h1>{NAME}</h1>
<p class="lede">Robotics engineer working on motion planning, trajectory optimization and control. MSE in Robotics at the University of Pennsylvania and BS in Robotics Engineering from WPI.</p>
<p class="actions"><a class="btn primary" href="{href('projects/', '')}">See projects</a>
<a class="btn" href="mailto:{EMAIL}">Email me</a>
<a class="btn" href="{LINKEDIN}" target="_blank" rel="noopener">LinkedIn</a></p>
</section>
<section><div class="section-head"><h2>Recent projects</h2><a href="{href('projects/', '')}">All projects &rarr;</a></div>
<div class="grid">{recent}</div></section>"""
    write("index.html", page(NAME, body, "", "Home", path=""))

    # 404 (GitHub Pages serves this for any missing path, so use root links)
    pre404 = "" if PREVIEW else "/"
    write("404.html", page("Page not found",
          f'<section class="page-head"><h1>Page not found</h1><p>That page moved or no longer exists. '
          f'<a href="{href("projects/", pre404)}">Browse all projects</a> or go <a href="{href("", pre404) if PREVIEW else "/"}">home</a>.</p></section>',
          pre404, path="404.html"))

    if not PREVIEW:
        urls = ["", "projects/", "about/"] + [f"post/{p['slug']}/" for p in posts]
        write("sitemap.xml", '<?xml version="1.0" encoding="UTF-8"?>\n<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">\n'
              + "".join(f"<url><loc>{SITE_URL}/{u}</loc></url>\n" for u in urls) + "</urlset>\n")
        write("robots.txt", f"User-agent: *\nAllow: /\nSitemap: {SITE_URL}/sitemap.xml\n")

    print(f"Built {len(posts)} projects into {os.path.relpath(OUT, ROOT)}/")


if __name__ == "__main__":
    main()
