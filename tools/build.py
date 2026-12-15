#!/usr/bin/env python3
"""Build the static site from tools/ventures.json. Run: python tools/build.py  (output committed; GitHub Pages serves it)."""
import html, json, os
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SUPABASE_URL = "https://wrcbzfzskhixvjkpojvn.supabase.co"
PUBLISHABLE_KEY = "sb_publishable_7FzxY_H6MoJSJQrl08kNeA_OM-nD5Ps"  # public by design: can only INSERT into waitlist
E = html.escape

CSS = """:root{--bg:#f6f5f1;--ink:#16181d;--muted:#5b616e;--line:#dcd9d0;--accent:#1f5eff;--card:#fff}
@media(prefers-color-scheme:dark){:root{--bg:#111317;--ink:#eef0f4;--muted:#a0a6b2;--line:#2a2e36;--accent:#7aa2ff;--card:#181b21}}
*{box-sizing:border-box}body{margin:0;background:var(--bg);color:var(--ink);font:17px/1.55 ui-sans-serif,system-ui,-apple-system,"Segoe UI",Roboto,sans-serif}
.wrap{max-width:880px;margin:0 auto;padding:28px 22px 80px}header{display:flex;justify-content:space-between;align-items:center;margin-bottom:56px}
.logo{font-weight:700;letter-spacing:.14em;text-transform:uppercase;font-size:14px;color:var(--ink);text-decoration:none}
nav a{color:var(--muted);text-decoration:none;font-size:15px;margin-left:18px}h1{font-size:clamp(34px,6vw,56px);line-height:1.05;letter-spacing:-.02em;margin:0 0 18px}
.sub{font-size:19px;color:var(--muted);max-width:640px}ul.pts{list-style:none;padding:0;margin:34px 0;display:grid;gap:12px}
ul.pts li{padding-left:28px;position:relative}ul.pts li:before{content:"";position:absolute;left:0;top:.6em;width:14px;height:2px;background:var(--accent)}
form{background:var(--card);border:1px solid var(--line);border-radius:14px;padding:22px;display:grid;gap:12px;max-width:520px}
input,textarea{font:inherit;padding:11px 12px;border:1px solid var(--line);border-radius:9px;background:var(--bg);color:var(--ink)}
label.chk{display:flex;gap:10px;align-items:center;color:var(--muted);font-size:15px}button{font:inherit;font-weight:600;padding:12px;border:0;border-radius:9px;background:var(--accent);color:#fff;cursor:pointer}
.msg{font-size:15px;color:var(--muted);min-height:1.4em}.grid{display:grid;grid-template-columns:repeat(auto-fit,minmax(240px,1fr));gap:16px;margin-top:36px}
.card{background:var(--card);border:1px solid var(--line);border-radius:14px;padding:20px;text-decoration:none;color:var(--ink)}
.card h3{margin:0 0 6px}.card p{margin:0;color:var(--muted);font-size:15px}.tag{display:inline-block;font-size:12px;letter-spacing:.08em;text-transform:uppercase;color:var(--accent);margin-bottom:10px}
footer{margin-top:72px;color:var(--muted);font-size:14px;border-top:1px solid var(--line);padding-top:18px}"""

JS = f"""async function join(e,v){{e.preventDefault();const f=e.target,m=f.querySelector('.msg');m.textContent='Sending...';
const body={{venture:v,email:f.email.value.trim(),role:f.role.value.trim()||null,would_pay:f.pay.checked,note:f.note.value.trim()||null}};
try{{const r=await fetch('{SUPABASE_URL}/rest/v1/waitlist',{{method:'POST',headers:{{'apikey':'{PUBLISHABLE_KEY}','Content-Type':'application/json','Prefer':'return=minimal'}},body:JSON.stringify(body)}});
if(r.ok||r.status===409){{f.reset();m.textContent="You're on the list. We'll email you when it's ready.";}}else{{m.textContent='Something went wrong. Please try again.';}}}}
catch(_){{m.textContent='Network error. Please try again.';}}}}"""

def page(title, body, desc):
    return f"""<!doctype html><html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<title>{E(title)}</title><meta name="description" content="{E(desc)}"><style>{CSS}</style></head><body><div class="wrap">
<header><a class="logo" href="../index.html">Meridian</a><nav><a href="../index.html#products">Products</a></nav></header>
{body}<footer>Meridian builds focused software that runs on your own machine or free infrastructure. No sales calls.</footer>
</div><script>{JS}</script></body></html>"""

def venture_page(v):
    pts = "".join(f"<li>{E(p)}</li>" for p in v["points"])
    demos = ""
    if v.get("demos"):
        links = "".join(f'<a class="card" href="{E(u)}"><h3>{E(t)}</h3><p>Open demo</p></a>' for t, u in v["demos"])
        demos = f'<h2 style="margin-top:44px">See it work</h2><p class="sub">{E(v.get("demo_note", ""))}</p><div class="grid">{links}</div>' 
    tag = "Early access" if v["status"] == "live" else "Coming soon"
    body = f"""<span class="tag">{tag}</span><h1>{E(v['headline'])}</h1><p class="sub">{E(v['sub'])}</p><ul class="pts">{pts}</ul>
<form onsubmit="join(event,'{v['id']}')"><strong>{E(v['cta'])}</strong>
<input name="email" type="email" required placeholder="Work email" autocomplete="email">
<input name="role" maxlength="80" placeholder="Your role (optional)">
<label class="chk"><input type="checkbox" name="pay"> I'd pay for this if it works as described</label>
<textarea name="note" maxlength="500" rows="3" placeholder="What would make this worth paying for? (optional)"></textarea>
<button type="submit">{E(v['cta'])}</button><div class="msg" aria-live="polite"></div></form>{demos}"""
    return page(f"{v['name']} | Meridian", body, v["sub"])

def index(vs):
    cards = "".join(f"""<a class="card" href="p/{v['id']}.html"><span class="tag">{'Early access' if v['status']=='live' else 'Coming soon'}</span>
<h3>{E(v['name'])}</h3><p>{E(v['headline'])}</p></a>""" for v in vs)
    body = f"""<h1>Focused software that runs on your terms</h1><p class="sub">Meridian builds small, sharp tools that turn messy and
public data into answers you can act on. They run on your own machine or free infrastructure, with your own AI keys.</p>
<div class="grid" id="products">{cards}</div>"""
    return page("Meridian", body, "Focused software that turns messy and public data into answers.").replace('href="../index.html', 'href="index.html')

def main():
    vs = json.load(open(os.path.join(ROOT, "tools", "ventures.json")))
    for v in vs:
        open(os.path.join(ROOT, "p", f"{v['id']}.html"), "w").write(venture_page(v))
    open(os.path.join(ROOT, "index.html"), "w").write(index(vs))
    print(f"built index + {len(vs)} pages")

if __name__ == "__main__":
    main()
