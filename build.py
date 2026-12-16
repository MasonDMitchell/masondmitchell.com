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
    @video <path.mp4 or Wix video id> [resolution] [| caption]
    @placeholder-video <poster image> | caption
    @loop <path.mp4> | caption   (silent autoplaying loop; a .webm beside it is tried first)
  front matter may also set hero: <image, or .mp4 with .webm and .jpg poster beside it> | caption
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
# Work history: (role, place, dates, [lines]). Lines can use [text](link).
EXPERIENCE = [
    ("Motion Planning & Controls Engineer III", "Pickle Robot Company, Charlestown, MA", "Feb 2025 – Jul 2026", [
        "Pickle builds robots that unload trucks.",
        "Led behavior analysis across behavior, perception, planning and navigation, and shipped planning and navigation features that improved overall system performance.",
        "Designed and built a new navigation stack from the ground up.",
        "Led the software and production rollout of a new gripper.",
        "Extended the planning and trajectory optimization with dynamics-aware pathing.",
    ]),
    ("Graduate Research Assistant", "Sung Robotics Lab, GRASP, University of Pennsylvania", "Jul 2023 – Jan 2025", [
        "Led simulation research for [TRUSSES](post/trusses-lunar-robot-teams/), a NASA LuSTR project, modeling lunar terrain mechanics and multi-robot locomotion.",
        "Built multi-robot coordination software used in real-world experiments.",
        "Built a deployable, ultra-light hyperextendable wing that lets a quadrotor adapt to different efficiency needs.",
    ]),
    ("Undergraduate Researcher", "Soft Robotics Lab, Worcester Polytechnic Institute", "Aug 2019 – May 2023", [
        "Developed a physics-based machine learning method that predicts a soft robot's position and force from magnetic fields, so mobile soft robots can work outside controlled setups.",
        "This became my [thesis](post/real-time-magnetic-sensing-for-soft-3-dof-continuum-robots/) and a [CASE 2021 paper](post/fast-probabilistic-3-d-curvature-proprioception-with-a-magnetic-soft-sensor/).",
    ]),
    ("NSF REU Fellow", "Sung Robotics Lab, University of Pennsylvania", "Jun 2022 – Aug 2022", [
        "Designed a [variable-stiffness coiled-spring actuator](post/design-and-control-of-a-tunable-stiffness-coiled-spring-actuator/) and a model for large nonlinear ring compressions (ICRA 2023).",
    ]),
]
# Papers: (authors, title, venue, link or ""). My name is bolded automatically.
PAPERS = [
    ("R. Holladay, S. Misra, M. Mitchell, A. R. Panyam, E. P. Santos, J. D. Caporale, S. Liu, Y. Zhang, J. Ruck, D. Jerolmack, F. Qian, M. Yim, C. Sung",
     "Characterizing Robot-Ground Interactions for Autonomous Lunar Construction",
     "International Symposium on Experimental Robotics (ISER), 2025", ""),
    ("A. R. Panyam, E. P. Santos, A. Puentes, M. Yang, M. Mitchell, J. D. Caporale, S. Misra, R. Holladay, C. Sung, M. Yim",
     "TRUSSES: A Multi-Robot Collaborative Experimental Platform",
     "International Symposium on Experimental Robotics (ISER), 2025", ""),
    ("M. D. Mitchell", "Real-Time Magnetic Sensing for Soft 3-DoF Continuum Robots",
     "Undergraduate Thesis, Worcester Polytechnic Institute, 2023", "https://digital.wpi.edu/downloads/794081609"),
    ("S. Misra, M. Mitchell, R. Chen, C. Sung", "Design and Control of a Tunable-Stiffness Coiled-Spring Actuator",
     "IEEE International Conference on Robotics and Automation (ICRA), 2023",
     "https://repository.upenn.edu/server/api/core/bitstreams/afd6c54b-baef-40be-b903-1339db5950a6/content"),
    ("M. D. Mitchell, F. E. Hurley, C. D. Onal", "Fast Probabilistic 3-D Curvature Proprioception with a Magnetic Soft Sensor",
     "IEEE International Conference on Automation Science and Engineering (CASE), 2021",
     "https://par.nsf.gov/servlets/purl/10309158"),
]
RESUME = "files/resume.pdf"  # drop a PDF here and a Resume link appears
CATEGORIES = ["Industry", "Research", "Coursework", "Independent Projects"]


# --preview builds a copy for viewing without the Wix images downloaded yet,
# with links that end in index.html.
PREVIEW = "--preview" in sys.argv
OUT = os.path.join(ROOT, "preview" if PREVIEW else "docs")


import hashlib
CSS_VERSION = hashlib.md5(open(os.path.join(STATIC, "css", "style.css"), "rb").read()).hexdigest()[:8]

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
    # each @directive line is its own block, even without a blank line around it
    body = re.sub(r"\n(?=@(img|video|placeholder-video|loop)\b)", "\n\n", body)
    body = re.sub(r"^(@(?:img|video|placeholder-video|loop)\b[^\n]*)\n(?=\S)", r"\1\n\n", body, flags=re.M)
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
        elif block.startswith("@loop"):
            # silent autoplaying loop (no controls); a .webm next to the .mp4 is used first
            spec, _, cap = block[len("@loop"):].partition("|")
            base = prefix + spec.strip()[:-4]
            capt = f"<figcaption>{inline(cap.strip(), prefix)}</figcaption>" if cap.strip() else ""
            out.append(f'<figure class="loop"><video autoplay muted loop playsinline preload="metadata" '
                       f'aria-label="{html.escape(cap.strip())}"><source src="{base}.webm" type="video/webm">'
                       f'<source src="{base}.mp4" type="video/mp4"></video>{capt}</figure>')
        elif block.startswith("@video"):
            spec, _, cap = block.partition("|")
            parts = spec.split()
            vid = parts[1]
            capt = f"<figcaption>{inline(cap.strip(), prefix)}</figcaption>" if cap.strip() else ""
            if PREVIEW and is_wix(vid):
                out.append(f"<figure>{placeholder('Video from your current site (downloads with fetch-images.sh)')}</figure>")
            else:
                src = prefix + (vid if not is_wix(vid) else f"videos/{vid}.mp4")
                attrs = 'controls preload="metadata" playsinline'
                out.append(f'<figure><video {attrs} src="{src}"></video>{capt}</figure>')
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
    nav = "".join(
        f'<a class="pill" href="{u}"{" target=\"_blank\" rel=\"noopener\"" if u.startswith("http") else ""}>{n}</a>'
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
<link rel="stylesheet" href="{prefix}css/style.css?v={CSS_VERSION}">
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
    keyf = (lambda p: "") if group is None else year if group == "year" else (lambda p: p["category"])
    for p in posts:
        k = keyf(p)
        if k != last:
            if last is not None:
                out.append("</div>")
            out.append((f'<h3 class="group">{html.escape(k)}</h3>' if k else "") + '<div class="cards">')
            last = k
        link = href("post/" + p["slug"] + "/", prefix)
        cover = p.get("cover") or ""
        thumb = f'<div class="thumb">{image(cover, prefix)}</div>' if cover else '<div class="thumb empty"></div>'
        meta = {None: f'{year(p)} · {p["category"]}', "year": p["category"]}.get(group, nice_date(p["date"]))
        out.append(f'<a class="card" href="{link}">{thumb}<div class="card-body">'
                   f'<h4>{html.escape(p["title"])}</h4>'
                   f'<p>{html.escape(re.sub(r"\[([^\]]+)\]\([^)]+\)", r"\1", p.get("summary", "")))}</p>'
                   f'<span class="pill">{html.escape(meta)}</span></div></a>')
    out.append("</div>")
    return "\n".join(out)


def contact():
    return (f'<p class="pills"><a class="pill btn" href="mailto:{EMAIL}">Email</a>'
            f'<a class="pill btn" href="{LINKEDIN}" target="_blank" rel="noopener">LinkedIn</a>'
            f'<a class="pill btn" href="{GITHUB}" target="_blank" rel="noopener">GitHub</a></p>'
            f'<p class="muted">{EMAIL}</p>')


def papers(prefix):
    items = []
    for authors, title, venue, url in PAPERS:
        a = html.escape(authors)
        a = re.sub(r"M\. (D\. )?Mitchell", lambda m: f"<strong>{m.group(0)}</strong>", a)
        t = html.escape(title)
        t = f'<a href="{url}" target="_blank" rel="noopener">{t}</a>' if url else t
        items.append(f"<li>{a}. {t}. <em>{html.escape(venue)}</em>.</li>")
    return f'<ul class="papers">{"".join(items)}</ul>'


def experience(prefix):
    out = []
    for role, place, dates, lines in EXPERIENCE:
        lis = "".join(f"<li>{inline(l, prefix)}</li>" for l in lines)
        out.append(f'<div class="job"><p class="job-head"><strong>{html.escape(role)}</strong>, {html.escape(place)}'
                   f'<span class="dates">{html.escape(dates)}</span></p><ul>{lis}</ul></div>')
    return "\n".join(out)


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
        tags = "".join(f'<span class="pill">{html.escape(t.strip())}</span>' for t in p.get("tags", "").split(",") if t.strip())
        newer = posts[i - 1] if i > 0 else None
        older = posts[i + 1] if i + 1 < len(posts) else None
        pn = '<nav class="pager">'
        pn += (f'<a href="{href("post/" + newer["slug"] + "/", pre)}">&larr; {html.escape(newer["title"])}</a>' if newer else "<span></span>")
        pn += (f'<a class="older" href="{href("post/" + older["slug"] + "/", pre)}">{html.escape(older["title"])} &rarr;</a>' if older else "<span></span>")
        pn += "</nav>"
        hero = ""
        if p.get("hero"):
            hsrc, _, hcap = p["hero"].partition("|")
            hsrc = hsrc.strip()
            if hsrc.endswith(".mp4"):
                # looping header animation: webm first, mp4 fallback, poster jpg while loading
                base = pre + hsrc[:-4]
                media = (f'<video autoplay muted loop playsinline preload="auto" poster="{base}.jpg" '
                         f'aria-label="{html.escape(hcap.strip())}">'
                         f'<source src="{base}.webm" type="video/webm"><source src="{base}.mp4" type="video/mp4"></video>')
            else:
                media = image(hsrc, pre, alt=hcap.strip())
            hero = (f'<figure class="hero">{media}'
                    + (f'<figcaption>{inline(hcap.strip(), pre)}</figcaption>' if hcap.strip() else "") + "</figure>")
        body = f"""{hero}<article class="post">
<h1>{html.escape(p['title'])}</h1>
<p class="meta">{nice_date(p['date'])} &middot; {html.escape(p['category'])}</p>{'<p class="pills">' + tags + '</p>' if tags else ''}
{render_body(p['body'], pre)}
{pn}
</article>"""
        write(f"post/{p['slug']}/index.html",
              page(p["title"], body, pre, desc=p.get("summary", TAGLINE), path=f"post/{p['slug']}/"))

    # all projects, by category
    ordered = [p for c in CATEGORIES for p in posts if p["category"] == c]
    body = f"""<h1>Projects</h1>
{project_list(ordered, "../", group="category")}"""
    write("projects/index.html", page("Projects", body, "../", path="projects/"))

    # about
    meta, about = parse(os.path.join(CONTENT, "about.md"))
    about = re.sub(r"<!--.*?-->", "", about, flags=re.S).strip()
    photo = image(meta["photo"], "../", alt="Mason Mitchell", cls="portrait") if meta.get("photo") else ""
    body = f"""<h1>About</h1>
<div class="intro">{photo}<div>{render_body(about, '../') if about else ''}<h2 class="first">Education</h2><ul class="facts">
<li><strong>University of Pennsylvania</strong>, MSE in Robotics, GRASP Lab, expected May 2027</li>
<li><strong>Worcester Polytechnic Institute</strong>, BS in Robotics Engineering with Distinction, 2023</li>
</ul></div></div>
<h2>Experience</h2>
{experience('../')}
<h2>Papers</h2>
{papers('../')}
<h2>Contact</h2>
{contact()}"""
    write("about/index.html", page("About", body, "../", path="about/"))

    # home: everything on one page
    body = f"""<h2 id="projects" class="first">Projects</h2>
{project_list(posts, "", group=None)}
<h2 id="experience">Experience</h2>
{experience('')}
<h2 id="papers">Papers</h2>
{papers('')}
<h2 id="contact">Contact</h2>
{contact()}"""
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
