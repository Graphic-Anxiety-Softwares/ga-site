#!/usr/bin/env python3
"""Check internal links/assets, banned strings in visible text, forms/scripts, and WCAG AA contrast of brand pairs."""
import os, re, sys, json, html
from html.parser import HTMLParser
from urllib.parse import urlparse, unquote
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
bad = []; nfiles = 0; nlinks = 0
class P(HTMLParser):
    def __init__(s): super().__init__(); s.refs=[]; s.text=[]; s.skip=0; s.tags=[]
    def handle_starttag(s, t, a):
        a = dict(a); s.tags.append(t)
        if t in ("script","style"): s.skip += 1
        for k in ("href","src","srcset","action"):
            if a.get(k): s.refs.append((t,k,a[k]))
        if t == "meta" and a.get("content"): s.text.append(a["content"])
        if t == "meta" and a.get("http-equiv","").lower()=="refresh":
            m = re.search(r"url=(.+)", a.get("content","")); m and s.refs.append((t,"refresh",m.group(1)))
    def handle_endtag(s, t):
        if t in ("script","style"): s.skip -= 1
    def handle_data(s, d):
        if not s.skip: s.text.append(d)
for dp, dn, fn in os.walk(ROOT):
    dn[:] = [d for d in dn if d != ".git"]
    for f in fn:
        path = os.path.join(dp, f)
        if f.endswith(".html"):
            nfiles += 1; p = P(); src = open(path, encoding="utf-8").read(); p.feed(src)
            rel = os.path.relpath(path, ROOT)
            for t,k,v in p.refs:
                u = urlparse(v.strip())
                if u.scheme in ("http","https","mailto") or v.startswith(("#","data:")): 
                    if u.scheme in ("http","https") and not u.netloc.endswith(("grants.gov","usaspending.gov","sam.gov","federalregister.gov","usitc.gov","www.w3.org")): bad.append(f"{rel}: unexpected external {v}")
                    continue
                nlinks += 1
                tgt = os.path.normpath(os.path.join(os.path.dirname(path), unquote(u.path))) if u.path else path
                if os.path.isdir(tgt): tgt = os.path.join(tgt, "index.html")
                if not os.path.exists(tgt): bad.append(f"{rel}: broken {k}={v}")
                elif u.fragment and tgt.endswith(".html") and f'id="{u.fragment}"' not in open(tgt,encoding="utf-8").read(): bad.append(f"{rel}: missing anchor {v}")
            vis = " ".join(p.text)
            if re.search(r"meridian", vis, re.I): bad.append(f"{rel}: 'Meridian' in visible text/meta")
            if "<form" in src or "supabase" in src.lower() or "apikey" in src.lower(): bad.append(f"{rel}: form/supabase")
            if rel in ("index.html",) or rel.startswith("p/"):
                if "<script" in src: bad.append(f"{rel}: script on brand page")
        elif f.endswith((".md",".json",".py",".yml")) and f not in ("check_site.py",):
            pass
# contrast
def lum(h):
    h=h.lstrip("#"); c=[int(h[i:i+2],16)/255 for i in (0,2,4)]
    c=[x/12.92 if x<=.03928 else ((x+.055)/1.055)**2.4 for x in c]; return .2126*c[0]+.7152*c[1]+.0722*c[2]
def cr(a,b):
    la,lb=sorted((lum(a),lum(b)),reverse=True); return (la+.05)/(lb+.05)
css = open(os.path.join(ROOT,"brand/brand.css")).read()
blocks = {"light": css.split(":root, [data-theme=\"light\"] {")[1].split("}")[0], "dark": css.split("[data-theme=\"dark\"] {")[1].split("}")[0]}
for th,b in blocks.items():
    v = dict(re.findall(r"--ga-([a-z-]+):\s*(#[0-9A-Fa-f]{6})", b))
    for fg in ("text","muted","accent"):
        for bg in ("bg","surface"):
            r = cr(v[fg], v[bg]); print(f"contrast {th} {fg} on {bg}: {r:.2f}")
            if r < 4.5: bad.append(f"contrast {th} {fg}/{bg} {r:.2f}")
print(f"checked {nfiles} html files, {nlinks} internal refs")
print("FAIL" if bad else "OK")
for b in bad: print(" -", b)
sys.exit(1 if bad else 0)
