#!/usr/bin/env python3
"""Builds index.html from tools/page.src.html + supporters.json.

Run after editing supporters.json:  python3 tools/build.py
(site.js also renders the band from supporters.json in the browser, so the live page
picks up JSON edits even if you forget; this keeps the no-JavaScript copy in step.)
"""
import html, json, pathlib

ROOT = pathlib.Path(__file__).resolve().parent.parent
EMAIL = "fms-sales@luffmans.com"
MAILTO = "mailto:" + EMAIL + "?subject=" + "Test%20unit%20request"
MAILTO_SENSOR = "mailto:" + EMAIL + "?subject=" + "Extra%20sensors"
e = lambda s: html.escape(s or "", quote=True)


def dots(on, total, warn=0):
    """One dot per respondent: `on` filled, then `warn` half-tone, rest empty."""
    cells = "".join('<i class="on"></i>' if i < on else '<i class="half"></i>' if i < on + warn else "<i></i>" for i in range(total))
    return f'<div class="dots" aria-hidden="true">{cells}</div>'


def supporters_html(data):
    shown = [x for x in data["entries"] if x.get("show")]
    sup = [x for x in shown if x["type"] == "supporter"]
    quotes = [x for x in shown if x["type"] == "quote"]
    notes = [x for x in shown if x["type"] in ("reviewer", "press")]
    out = [f'<div class="band-head"><h2 class="band-label" id="supporters-h">{e(data.get("label", "Supporters"))}</h2></div>']
    if sup:
        items = []
        for x in sup:
            mark = (f'<img src="{e(x["logo"])}" alt="{e(x["name"])}" loading="lazy" decoding="async">' if x.get("logo")
                    else f'<span class="wordmark">{e(x["name"])}</span>')
            inner = f'<span class="mark">{mark}</span>' + (f'<span class="line">{e(x["line"])}</span>' if x.get("line") else "")
            if x.get("link"):
                inner = f'<a href="{e(x["link"])}" rel="noopener">{inner}</a>'
            items.append(f'<li class="sup">{inner}</li>')
        out.append('<ul class="sup-row">' + "".join(items) + "</ul>")
    if quotes or notes:
        v = ['<div class="voices">']
        for q in quotes[:1]:
            who = f'<b>{e(q["name"])}</b>' + (f', {e(q["title"])}' if q.get("title") else "")
            v.append(f'<figure class="quote"><blockquote>&ldquo;{e(q["line"])}&rdquo;</blockquote><figcaption>{who}</figcaption></figure>')
        n = ['<div class="notes">']
        for x in notes:
            if x["type"] == "reviewer":
                n.append(f'<p><span class="k">Technical review</span>{e(x["line"])}</p>')
            else:
                name = f'<a href="{e(x["link"])}" rel="noopener">{e(x["name"])}</a>' if x.get("link") else e(x["name"])
                n.append(f'<p><span class="k">Featured in</span>{name}</p>')
        n.append("</div>")
        v.append("".join(n) + "</div>")
        out.append("".join(v))
    return "".join(out)


MAKER_FALLBACK = '''<img src="uploads/site/images/v3-bench-unit.jpg" width="1400" height="1053" loading="lazy" decoding="async" alt="The v3 sensor in its clear sealed case next to a small solar panel on grass, apartment towers in the background">
      <figcaption>The v3 sensor on test in Manila.</figcaption>'''
MAKER_PHOTO = '''<img src="uploads/site/images/rhys-with-v3.jpg" width="{w}" height="{h}" loading="lazy" decoding="async" alt="Me kneeling on the grass and pointing at the v3 sensor and its solar panel">
      <span class="callout" style="left:{cx}%;top:{cy}%">The v3 sensor</span>
      <figcaption>Me with the v3 sensor during testing in Manila.</figcaption>'''


def main():
    src = (ROOT / "tools/page.src.html").read_text()
    data = json.loads((ROOT / "supporters.json").read_text())
    maker = MAKER_FALLBACK
    cfg = ROOT / "tools/maker.json"
    if cfg.exists():
        m = json.loads(cfg.read_text())
        maker = MAKER_PHOTO.format(**m)
    rep = {
        "{{MAILTO}}": MAILTO, "{{MAILTO_SENSOR}}": MAILTO_SENSOR, "{{EMAIL}}": EMAIL,
        "{{SUPPORTERS}}": supporters_html(data),
        "{{DOTS_A}}": dots(52, 151, 43), "{{DOTS_B}}": dots(120, 165), "{{DOTS_C}}": dots(43, 150),
        "{{KITS}}": "<span></span>" * 12,
        "{{MAKER_FIGURE}}": maker,
    }
    for k, v in rep.items():
        src = src.replace(k, v)
    assert "{{" not in src, "unfilled placeholder"
    (ROOT / "index.html").write_text(src)
    print("index.html built")


if __name__ == "__main__":
    main()
