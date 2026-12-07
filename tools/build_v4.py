#!/usr/bin/env python3
"""Builds the Apple-style (v4) page from v4/page.src.html + supporters.json.
   python3 tools/build_v4.py            -> v4/index.html (preview, assets one level up)
   python3 tools/build_v4.py --root     -> index.html at the site root"""
import html, json, pathlib, re, sys
ROOT = pathlib.Path(__file__).resolve().parent.parent
e = lambda s: html.escape(s or "", quote=True)
at_root = "--root" in sys.argv
pre = "" if at_root else "../"
EMAIL = "fms-sales@luffmans.com"

def icon(name):
    f = ROOT / "uploads/icons" / f"ui-{name}.svg"
    if not f.exists():
        paths = {"pause": '<path d="M9 5v14M15 5v14"/>', "chevron-right": '<path d="m9 6 6 6-6 6"/>',
                 "check": '<path d="M5 12.5l4.5 4.5L19 7.5"/>', "plus": '<path d="M12 5v14M5 12h14"/>'}
        if name in paths:
            return f'<svg viewBox="0 0 24 24" width="16" height="16" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true" focusable="false">{paths[name]}</svg>'
        raise SystemExit(f"missing icon {name}")
    s = f.read_text()
    s = re.sub(r'\s(role|aria-label|class)="[^"]*"', "", s)
    s = s.replace("<svg ", '<svg aria-hidden="true" focusable="false" ', 1)
    return s

def supporters(d):
    rows = []
    for x in [x for x in d["entries"] if x.get("show") and x["type"] in ("supporter", "reviewer", "press")]:
        name = x["name"]
        line = x.get("line") or {"supporter": "Supporter", "reviewer": "Technical review", "press": "Featured in the press"}[x["type"]]
        if x["type"] == "reviewer":
            name, line = "Manila Observatory", "Its Data and Sensor Development Laboratory reviewed the wiring and power design"
        mark = f'<img src="{pre}{e(x["logo"])}" alt="{e(x["name"])}">' if x.get("logo") else f'<span class="sup__name">{e(name)}</span>'
        inner = f'<span class="sup__mark">{mark}</span><span class="sup__line">{e(line)}</span>'
        rows.append(f'<li class="sup"><a href="{e(x["link"])}" rel="noopener">{inner}</a></li>' if x.get("link") else f'<li class="sup">{inner}</li>')
    return "".join(rows)

GROUPS = [("supporter", "Backing the project"), ("reviewer", "Checked the design"), ("press", "Press and features")]
def shown(d):
    return [x for x in d["entries"] if x.get("show") and x["type"] in ("supporter", "reviewer", "press")]

def supporters_all(d):
    out = []
    for t, title in GROUPS:
        items = []
        for x in [x for x in shown(d) if x["type"] == t]:
            name = "Manila Observatory" if t == "reviewer" else x["name"]
            line = ("Its Data and Sensor Development Laboratory reviewed the wiring and power design" if t == "reviewer"
                    else x.get("line") or {"supporter": "Supporter", "press": "Featured in the press"}[t])
            ini = "".join(w[0] for w in re.findall(r"[A-Z][A-Za-z]+", name) if w not in ("And", "The", "Of"))[:2]
            mark = f'<img src="{pre}{e(x["logo"])}" alt="" loading="lazy">' if x.get("logo") else f'<b aria-hidden="true">{e(ini)}</b>'
            body = f'<span class="card__mark">{mark}</span><span class="card__name">{e(name)}</span><span class="card__line">{e(line)}</span>'
            items.append(f'<li><a class="card" href="{e(x["link"])}" rel="noopener">{body}</a></li>' if x.get("link") else f'<li><div class="card">{body}</div></li>')
        if items:
            out.append(f'<section class="dlg__group"><h3>{title} <span>{len(items)}</span></h3><ul class="cards">{"".join(items)}</ul></section>')
    return "".join(out)

d = json.loads((ROOT / "supporters.json").read_text())
q = next(x for x in d["entries"] if x["type"] == "quote" and x.get("show"))
src = (ROOT / "v4/page.src.html").read_text()
sup = supporters(d)
rep = {
    "{{ROOT}}": pre, "{{CSS}}": ("v4/page.css" if at_root else "page.css") + "?v=" + __import__("hashlib").sha1((ROOT / "v4/page.css").read_bytes()).hexdigest()[:8],
    "{{MAILTO}}": f"mailto:{EMAIL}?subject=Test%20unit%20request",
    "{{SUPPORTERS}}": sup, "{{SUP_ALL}}": supporters_all(d), "{{SUP_COUNT}}": str(len(shown(d))),
    "{{SUPPORTERS_COPY}}": re.sub(r'<a href=', '<a tabindex="-1" href=', sup),
    "{{QUOTE}}": e(q["line"]), "{{QUOTE_BY}}": e(q["name"]) + (f', {e(q["title"])}' if q.get("title") else ""),
}
for k, v in rep.items():
    src = src.replace(k, v)
src = re.sub(r"\{\{ICON:([a-z-]+)\}\}", lambda m: icon(m.group(1)), src)
assert "{{" not in src, re.findall(r"\{\{[^}]+\}\}", src)
out = ROOT / ("index.html" if at_root else "v4/index.html")
out.write_text(src)
print("built", out.relative_to(ROOT))
