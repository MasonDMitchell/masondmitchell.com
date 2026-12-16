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
TAGLINE = "Mason Mitchell, robotics engineer working on motion planning and trajectory optimization."
EMAIL = "mason.mitchellzone@gmail.com"
LINKEDIN = "https://www.linkedin.com/in/mason-davis-mitchell/"
GITHUB = "https://github.com/MasonDMitchell"
# Papers listed on the home and About pages: (title, link)
PAPERS = [
    ("Real-Time Magnetic Sensing for Soft 3-DoF Continuum Robots", "https://digital.wpi.edu/downloads/794081609"),
    ("Design and Control of a Tunable-Stiffness Coiled-Spring Actuator", "https://repository.upenn.edu/server/api/core/bitstreams/afd6c54b-baef-40be-b903-1339db5950a6/content"),
    ("Fast Probabilistic 3-D Curvature Proprioception with a Magnetic Soft Sensor", "https://par.nsf.gov/servlets/purl/10309158"),
]
RESUME = "files/resume.pdf"  # drop a PDF here and a Resume link appears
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


def page(title, body, prefix, desc=TAGLINE, path=""):
    links = [("Projects", href("projects/", prefix)), ("About", href("about/", prefix))]
    if os.path.exists(os.path.join(STATIC, RESUME)):
        links.append(("Resume", prefix + RESUME))
    links += [("GitHub", GITHUB), ("LinkedIn", LINKEDIN), ("Email", "mailto:" + EMAIL)]
    nav = " ".join(
        f'<a href="{u}"{" target=\"_blank\" rel=\"noopener\"" if u.startswith("http") else ""}>{n}</a>'
        for n, u in links)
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
<link rel="icon" href="{prefix}favicon.svg" type="image/svg+xml">
<link rel="stylesheet" href="{prefix}css/style.css">
{extra}
</head>
<body>
<div class="page">
<header class="site">
<a class="name" href="{href('', prefix)}">{NAME}</a>
<nav>{nav}</nav>
</header>
<main>
{body}
</main>
<footer class="site">
<p>{NAME} &middot; <a href="mailto:{EMAIL}">{EMAIL}</a></p>
</footer>
</div>
</body>
</html>
"""


def year(p):
    return p["date"][:4]


def project_list(posts, prefix, group="year"):
    out, last = [], None
    keyf = year if group == "year" else (lambda p: p["category"])
    for p in posts:
        k = keyf(p)
        if k != last:
            if last is not None:
                out.append("</ul>")
            out.append(f'<h3 class="group">{html.escape(k)}</h3><ul class="projects">')
            last = k
        link = href("post/" + p["slug"] + "/", prefix)
        cover = p.get("cover") or ""
        thumb = f'<a class="thumb" href="{link}" tabindex="-1" aria-hidden="true">{image(cover, prefix)}</a>' if cover else ""
        meta = nice_date(p["date"]) if group != "year" else p["category"]
        out.append(f'<li>{thumb}<div><a class="title" href="{link}">{html.escape(p["title"])}</a>'
                   f'<p>{inline(p.get("summary", ""), prefix)}</p><p class="meta">{html.escape(meta)}</p></div></li>')
    out.append("</ul>")
    return "\n".join(out)


def papers(prefix):
    items = "".join(f'<li><a href="{u}" target="_blank" rel="noopener">{html.escape(t)}</a></li>' for t, u in PAPERS)
    return f'<ul class="papers">{items}</ul>'


def write(rel, text):
    path = os.path.join(OUT, rel)
    os.makedirs(os.path.dirname(path), exist_ok=True)
    open(path, "w", encoding="utf-8").write(text)


# ---------- build ----------

def main():
    os.makedirs(OUT, exist_ok=True)
    for dirpath, _, files in os.walk(STATIC):
        for f in files:
            src = os.path.join(dirpath, f)
            rel = os.path.relpath(src, STATIC)
            if PREVIEW and (rel == "CNAME" or rel.startswith("videos")):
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

    # project pages, kept at /post/<slug>/ so links to the old Wix site still work
    for i, p in enumerate(posts):
        pre = "../../"
        tags = ", ".join(html.escape(t.strip()) for t in p.get("tags", "").split(",") if t.strip())
        newer = posts[i - 1] if i > 0 else None
        older = posts[i + 1] if i + 1 < len(posts) else None
        pn = '<nav class="pager">'
        pn += (f'<a href="{href("post/" + newer["slug"] + "/", pre)}">&larr; {html.escape(newer["title"])}</a>' if newer else "<span></span>")
        pn += (f'<a class="older" href="{href("post/" + older["slug"] + "/", pre)}">{html.escape(older["title"])} &rarr;</a>' if older else "<span></span>")
        pn += "</nav>"
        body = f"""<article class="post">
<h1>{html.escape(p['title'])}</h1>
<p class="meta">{nice_date(p['date'])} &middot; {html.escape(p['category'])}{' &middot; ' + tags if tags else ''}</p>
{render_body(p['body'], pre)}
{pn}
</article>"""
        write(f"post/{p['slug']}/index.html",
              page(p["title"], body, pre, desc=p.get("summary", TAGLINE), path=f"post/{p['slug']}/"))

    # all projects, by category
    ordered = [p for c in CATEGORIES for p in posts if p["category"] == c]
    body = f"""<h1>Projects</h1>
<p>Everything I've put up so far, newest first in each section.</p>
{project_list(ordered, "../", group="category")}"""
    write("projects/index.html", page("Projects", body, "../", path="projects/"))

    # about
    meta, about = parse(os.path.join(CONTENT, "about.md"))
    about = re.sub(r"<!--.*?-->", "", about, flags=re.S).strip()
    photo = image(meta["photo"], "../", alt="Mason Mitchell", cls="portrait") if meta.get("photo") else ""
    body = f"""<h1>About</h1>
<div class="intro">{photo}<div>{render_body(about, '../')}</div></div>
<h2>Education</h2>
<ul class="plain">
<li><strong>University of Pennsylvania</strong>, MSE in Robotics</li>
<li><strong>Worcester Polytechnic Institute</strong>, BS in Robotics Engineering, 2023</li>
</ul>
<h2>Papers</h2>
{papers('../')}
<h2>Get in touch</h2>
<p>Email me at <a href="mailto:{EMAIL}">{EMAIL}</a>, or find me on <a href="{LINKEDIN}" target="_blank" rel="noopener">LinkedIn</a> and <a href="{GITHUB}" target="_blank" rel="noopener">GitHub</a>.</p>"""
    write("about/index.html", page("About", body, "../", path="about/"))

    # home: everything on one page
    hello = render_body(about.split("\n\n")[0], "")
    photo = image(meta["photo"], "", alt="Mason Mitchell", cls="portrait") if meta.get("photo") else ""
    body = f"""<section class="intro">{photo}<div>
<h1>Hi, I'm Mason.</h1>
{hello}
<p><a href="{href('about/', '')}">More about me</a></p>
</div></section>
<h2 id="projects">Projects</h2>
{project_list(posts, "")}
<h2 id="papers">Papers</h2>
{papers('')}
<h2 id="contact">Get in touch</h2>
<p>The best way to reach me is email: <a href="mailto:{EMAIL}">{EMAIL}</a>. I'm also on <a href="{LINKEDIN}" target="_blank" rel="noopener">LinkedIn</a> and <a href="{GITHUB}" target="_blank" rel="noopener">GitHub</a>.</p>"""
    write("index.html", page(NAME, body, "", path=""))

    pre404 = "" if PREVIEW else "/"
    write("404.html", page("Page not found",
          f'<h1>Page not found</h1><p>That page moved or doesn\'t exist anymore. '
          f'Try the <a href="{href("projects/", pre404)}">project list</a> or the <a href="{href("", pre404) if PREVIEW else "/"}">home page</a>.</p>',
          pre404, path="404.html"))

    if not PREVIEW:
        urls = ["", "projects/", "about/"] + [f"post/{p['slug']}/" for p in posts]
        write("sitemap.xml", '<?xml version="1.0" encoding="UTF-8"?>\n<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">\n'
              + "".join(f"<url><loc>{SITE_URL}/{u}</loc></url>\n" for u in urls) + "</urlset>\n")
        write("robots.txt", f"User-agent: *\nAllow: /\nSitemap: {SITE_URL}/sitemap.xml\n")

    print(f"Built {len(posts)} projects into {os.path.relpath(OUT, ROOT)}/")


if __name__ == "__main__":
    main()
