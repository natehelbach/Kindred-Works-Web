"""Turn the Claude design (.dc.html) files into plain static HTML pages.

Usage: python build_redesign.py <design_dir> <asset_map_file> <downloads_dir> <out_dir>
"""
import re
import shutil
import sys
from pathlib import Path

design, map_file, downloads, out = (Path(p) for p in sys.argv[1:5])
repo = design.parent
out.mkdir(parents=True, exist_ok=True)
assets_dir = out / "assets"
assets_dir.mkdir(exist_ok=True)

# ---- assets: /_blob/<id> -> assets/<id>.<ext>
blob_ids = set()
for f in design.glob("*.dc.html"):
    blob_ids |= set(re.findall(r"/_blob/([0-9a-f]{32})", f.read_text(encoding="utf-8")))

local = {}
for line in map_file.read_text().splitlines():
    bid, ext, rel = line.split(" ", 2)
    local[bid] = (ext, repo / rel)

blob_name = {}
missing = []
for bid in sorted(blob_ids):
    if bid in local:
        ext, src = local[bid]
    else:
        hits = list(downloads.glob(bid + ".*"))
        if not hits:
            missing.append(bid)
            continue
        src = hits[0]
        ext = src.suffix.lstrip(".")
    name = f"{bid}.{ext}"
    shutil.copyfile(src, assets_dir / name)
    blob_name[bid] = name
if missing:
    sys.exit("missing assets: " + " ".join(missing))

shutil.copyfile(design / "ds/kindred-works/tokens.css", assets_dir / "tokens.css")


def page_name(dc):
    stem = dc.replace(".dc.html", "")
    return "index.html" if stem == "Main" else stem + ".html"


def fix_refs(html):
    html = re.sub(r"/_blob/([0-9a-f]{32})", lambda m: "assets/" + blob_name[m.group(1)], html)
    html = re.sub(r'href="([A-Za-z]+)\.dc\.html([#"][^"]*)?"',
                  lambda m: f'href="{page_name(m.group(1) + ".dc.html")}{(m.group(2) or "").rstrip(chr(34))}"', html)
    return html


def parts(path):
    src = path.read_text(encoding="utf-8")
    title = re.search(r"<title>(.*?)</title>", src, re.S).group(1)
    style = re.search(r"<helmet>\s*<style>(.*?)</style>\s*</helmet>", src, re.S).group(1)
    body = re.search(r"</helmet>(.*)</x-dc>", src, re.S).group(1).strip()
    return title, style, body


# ---- shared pieces
_, _, footer_html = parts(design / "Footer.dc.html")

NAV = [("impact", "Our Impact", "OurImpact.html"), ("projects", "Our Projects", "OurProjects.html"),
       ("way", "Our Way", "OurWay.html"), ("team", "Our Team", "OurTeam.html"),
       ("contact", "Contact Us", "Contact.html")]

HEADER_CSS = """
.kw-header{font-family:'Brown LL','Brown',Arial,sans-serif;color:#000;background:#fff;border-bottom:1px solid #ede6de}
.kw-header .bar{max-width:1280px;margin:0 auto;padding:12px 40px;box-sizing:border-box;min-height:76px;display:flex;flex-wrap:wrap;align-items:center;justify-content:space-between;gap:12px 32px}
.kw-header .logo{display:flex;align-items:center;min-height:44px;text-decoration:none}
.kw-header .logo img{display:block;height:24px;width:auto}
.kw-header .wide{display:flex;flex-wrap:wrap;gap:4px 28px}
.kw-header .wide a{display:inline-flex;align-items:center;min-height:44px;font-size:15px;color:#000;text-decoration:none;border-bottom:2px solid transparent}
.kw-header .wide a[aria-current]{border-bottom-color:#092b1a}
.kw-header .toggle{display:none;align-items:center;justify-content:center;width:44px;height:44px;padding:0;background:transparent;border:0;color:#000;cursor:pointer}
.kw-header .toggle .close{display:none}
.kw-header .drawer{display:none;max-width:1280px;margin:0 auto;padding:8px 40px 24px;box-sizing:border-box;flex-direction:column;border-top:1px solid #ede6de}
.kw-header .drawer a{display:flex;align-items:center;min-height:52px;font-size:22px;letter-spacing:-0.02em;color:#000;text-decoration:none;border-bottom:1px solid #ede6de}
@media (max-width:759px){
 .kw-header .wide{display:none}
 .kw-header .toggle{display:inline-flex}
 .kw-header.open .drawer{display:flex}
 .kw-header.open .toggle .open{display:none}
 .kw-header.open .toggle .close{display:block}
}
"""

HEADER_JS = """<script>
document.querySelectorAll('.kw-header .toggle').forEach(function(b){b.addEventListener('click',function(){
var h=b.closest('.kw-header');var o=h.classList.toggle('open');b.setAttribute('aria-expanded',o);b.setAttribute('aria-label',o?'Close menu':'Open menu');});});
</script>"""


def header(active, logo):
    current = ' aria-current="page"'

    def links():
        return "\n".join(
            f'<a href="{href}"{current if key == active else ""}>{label}</a>'
            for key, label, href in NAV)
    return f"""<header class="kw-header">
<div class="bar">
<a class="logo" href="index.html" aria-label="Kindred Works home"><img src="{logo}" alt="Kindred Works"></a>
<nav class="wide" aria-label="Main">
{links()}
</nav>
<button type="button" class="toggle" aria-label="Open menu" aria-expanded="false">
<svg class="open" width="24" height="24" viewBox="0 0 24 24" aria-hidden="true" fill="none" stroke="currentColor" stroke-width="1.6" stroke-linecap="round"><path d="M4 7h16M4 12h16M4 17h16"></path></svg>
<svg class="close" width="24" height="24" viewBox="0 0 24 24" aria-hidden="true" fill="none" stroke="currentColor" stroke-width="1.6" stroke-linecap="round"><path d="M6 6l12 12M18 6L6 18"></path></svg>
</button>
</div>
<nav class="drawer" aria-label="Main">
{links()}
</nav>
</header>"""


logo_src = "/_blob/" + re.search(r'aria-label="Kindred Works home".*?/_blob/([0-9a-f]{32})',
                                 (design / "Header.dc.html").read_text(encoding="utf-8"), re.S).group(1)

# ---- pages
SKIP = {"Header.dc.html", "Footer.dc.html"}
built = []
for f in sorted(design.glob("*.dc.html")):
    if f.name in SKIP or f.name.startswith("Phone"):
        continue
    title, style, body = parts(f)
    body = re.sub(r'<dc-import name="Header" active="(\w+)"[^>]*></dc-import>',
                  lambda m: header(m.group(1), logo_src), body)
    body = re.sub(r'<dc-import name="Footer"[^>]*></dc-import>', lambda m: footer_html, body)

    if f.name == "Contact.dc.html":
        # Static site has no form backend: drop the fake "Thank you" state and
        # let the form open the visitor's email app addressed to info@.
        body = re.sub(r'<sc-if value="\{\{ sent \}\}".*?</sc-if>', "", body, flags=re.S)
        body = re.sub(r'<sc-if value="\{\{ notSent \}\}"[^>]*>(.*?)</sc-if>', r"\1", body, flags=re.S)
        body = body.replace("<form ", '<form action="mailto:info@kindredworks.ca" method="post" enctype="text/plain" ', 1)
        body = body.replace('Name<input type="text"', 'Name<input type="text" name="name"')
        body = body.replace('Email<input type="email"', 'Email<input type="email" name="email"')
        body = body.replace('Message<textarea', 'Message<textarea name="message"')
        body = re.sub(r'<button type="button"([^>]*?) onClick="\{\{ send \}\}">', r'<button type="submit"\1>', body)

    leftovers = re.findall(r"\{\{.*?\}\}|<sc-|<dc-import", body)
    if leftovers:
        sys.exit(f"{f.name}: unconverted template parts {leftovers[:5]}")

    html = f"""<!doctype html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>{title}</title>
<link rel="stylesheet" href="assets/tokens.css">
<style>
{style.strip()}
{HEADER_CSS.strip()}
</style>
</head>
<body>
{body}
{HEADER_JS}
</body>
</html>
"""
    name = page_name(f.name)
    (out / name).write_text(fix_refs(html), encoding="utf-8")
    built.append(name)

print(f"built {len(built)} pages, {len(blob_name)} assets")
print(" ".join(built))
