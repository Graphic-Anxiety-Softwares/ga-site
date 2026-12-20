#!/usr/bin/env python3
"""Build the static site from tools/ventures.json. Run: python tools/build.py  (output committed; GitHub Pages serves it).
Static pages only: no forms, no scripts, no trackers, no third-party requests."""
import html, json, os
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
E = html.escape
CO = "Graphic Anxiety Softwares"
DIV = {"software": ("GA Software", "Software products, all in development."),
       "games": ("GA Games", "Public name: Graphic Anxiety Games. In development.")}
LEGACY = {"meridian_local": "graphic_anxiety_local"}  # old page URLs kept as plain redirect pages

CSS = """*{box-sizing:border-box}body{margin:0;line-height:1.55;font-size:var(--ga-text-base)}
a{color:var(--ga-accent)}a:focus-visible{outline:3px solid var(--ga-text);outline-offset:2px}
.wrap{max-width:880px;margin:0 auto;padding:var(--ga-space-5) var(--ga-space-5) var(--ga-space-8)}
header{display:flex;justify-content:space-between;align-items:center;margin-bottom:var(--ga-space-7)}
header img{height:32px;width:auto;display:block}nav a{color:var(--ga-muted);text-decoration:none;margin-left:var(--ga-space-4);font-size:var(--ga-text-sm)}
h1{font-size:clamp(31px,6vw,var(--ga-text-display));line-height:1.1;margin:0 0 var(--ga-space-4);font-weight:var(--ga-weight-black)}
h2{font-size:var(--ga-text-xl);margin:var(--ga-space-7) 0 var(--ga-space-2)}
.sub{font-size:var(--ga-text-lg);color:var(--ga-muted);max-width:640px;margin:0 0 var(--ga-space-4)}
ul.pts{padding-left:var(--ga-space-5);margin:var(--ga-space-5) 0;display:grid;gap:var(--ga-space-2)}
.grid{display:grid;grid-template-columns:repeat(auto-fit,minmax(240px,1fr));gap:var(--ga-space-4);margin-top:var(--ga-space-4)}
a.card{display:block;text-decoration:none;color:var(--ga-text);border-radius:var(--ga-radius-lg)}a.card:hover{border-color:var(--ga-accent)}
.card h3{margin:0 0 var(--ga-space-1)}.card p{margin:0;color:var(--ga-muted);font-size:var(--ga-text-sm)}
.tag{display:inline-block;font-size:var(--ga-text-xs);letter-spacing:.08em;text-transform:uppercase;color:var(--ga-accent);font-weight:var(--ga-weight-bold);margin-bottom:var(--ga-space-2)}
.note{border-left:4px solid var(--ga-accent);padding-left:var(--ga-space-4);color:var(--ga-muted);max-width:640px}
footer{margin-top:var(--ga-space-8);color:var(--ga-muted);font-size:var(--ga-text-sm);border-top:1px solid var(--ga-line);padding-top:var(--ga-space-4)}"""

def page(title, body, desc, up="", url=""):
    t = E(title); d = E(desc)
    return f"""<!doctype html><html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<title>{t}</title><meta name="description" content="{d}">
<meta property="og:site_name" content="{CO}"><meta property="og:title" content="{t}"><meta property="og:description" content="{d}"><meta property="og:type" content="website">
<meta name="twitter:card" content="summary"><meta name="twitter:title" content="{t}"><meta name="twitter:description" content="{d}">
<link rel="icon" type="image/svg+xml" href="{up}brand/mark-dark.svg"><link rel="stylesheet" href="{up}brand/brand.css"><style>{CSS}</style></head><body><div class="wrap">
<header><a href="{up}index.html"><picture><source media="(prefers-color-scheme: dark)" srcset="{up}brand/wordmark-dark.svg"><img src="{up}brand/wordmark-light.svg" alt="{CO}" width="180" height="32"></picture></a><nav><a href="{up}index.html#products">Products</a></nav></header>
{body}<footer>{CO}. Everything on this site is in development: nothing here is available to use or buy yet. Sample pages use made-up data and say so. This site has no forms, cookies or trackers.</footer>
</div></body></html>"""

def venture_page(v):
    pts = "".join(f"<li>{E(p)}</li>" for p in v["points"])
    demos = ""
    if v.get("demos"):
        links = "".join(f'<a class="card ga-card" href="{E(u)}"><h3>{E(t)}</h3><p>Open sample</p></a>' for t, u in v["demos"])
        demos = f'<h2>See a sample</h2><p class="sub">{E(v.get("demo_note", ""))}</p><div class="grid">{links}</div>'
    dn = DIV[v["division"]][0]
    body = f"""<span class="tag">{dn} &middot; In development</span><h1>{E(v['name'])}</h1><p class="sub">{E(v['sub'])}</p><ul class="pts">{pts}</ul>
<p class="note">In development. Nothing here is available to use or buy yet, and this site does not collect any information.</p>{demos}"""
    return page(f"{v['name']} | {CO}", body, v["sub"], up="../")

def redirect_page(new):
    return f"""<!doctype html><html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<title>Moved | {CO}</title><meta name="robots" content="noindex"><meta http-equiv="refresh" content="0; url={new}.html"><link rel="canonical" href="{new}.html"><link rel="icon" type="image/svg+xml" href="../brand/mark-dark.svg"></head>
<body><p>This page moved to <a href="{new}.html">its new address</a>.</p></body></html>"""

def index(vs):
    secs = ""
    for key, (name, blurb) in DIV.items():
        cards = "".join(f"""<a class="card ga-card" href="p/{v['id']}.html"><span class="tag">In development</span>
<h3>{E(v['name'])}</h3><p>{E(v['headline'])}</p></a>""" for v in vs if v["division"] == key)
        secs += f'<h2>{name}</h2><p class="sub">{blurb}</p><div class="grid">{cards}</div>'
    body = f"""<h1>{CO}</h1><p class="sub">We are building focused software and games. Everything on this site is in development: nothing here is available to use, buy or sign up for yet.</p>
<div id="products">{secs}</div>
<h2>Other divisions</h2><p class="sub">GA Apps, GA Records and GA Labs.</p>"""
    return page(CO, body, "Graphic Anxiety Softwares: focused software and games, in development.").replace('href="../index.html', 'href="index.html')

def main():
    vs = json.load(open(os.path.join(ROOT, "tools", "ventures.json")))
    for v in vs:
        open(os.path.join(ROOT, "p", f"{v['id']}.html"), "w").write(venture_page(v))
    for old, new in LEGACY.items():
        open(os.path.join(ROOT, "p", f"{old}.html"), "w").write(redirect_page(new))
    open(os.path.join(ROOT, "index.html"), "w").write(index(vs))
    print(f"built index + {len(vs)} pages + {len(LEGACY)} redirect(s)")

if __name__ == "__main__":
    main()
