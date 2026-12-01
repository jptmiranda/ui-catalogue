"""Builds the Markdown catalogue from gallery/data.json.

Writes two copies with the same structure:
  catalogue/   for the repo (image paths relative to the repo)
  wiki/        for the GitHub wiki (image URLs on raw.githubusercontent.com)

Usage: python3 scripts/build_catalogue.py
"""
import json, os, re, shutil
from collections import defaultdict
from urllib.parse import quote

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
REPO = "Danil0v3s/ui-catalogue"
RAW = f"https://raw.githubusercontent.com/{REPO}/main/"
data = json.load(open(os.path.join(ROOT, "gallery/data.json")))
designs, apps = data["designs"], data["apps"]

SHOTS = 100  # screens per app page
SECTION_ORDER = ["Apps & Screenshots", "Sites", "UI Elements", "Motion", "Graphic", "Ads", "Other"]

def slug(*parts):
    s = "-".join(p for p in parts if p)
    s = s.replace("&", "and")
    return re.sub(r"[^A-Za-z0-9]+", "-", s).strip("-")

def cell(s):
    return (s or "").replace("|", "\\|").replace("\n", " ").strip()

class Target:
    def __init__(self, out, wiki):
        self.out, self.wiki = out, wiki
    def media(self, p):
        return RAW + quote(p) if self.wiki else "../" + quote(p)
    def page(self, name):
        return name if self.wiki else name + ".md"
    def write(self, name, text):
        with open(os.path.join(self.out, name + ".md"), "w") as f:
            f.write(text.rstrip() + "\n")

def design_table(t, rows):
    out = ["| Preview | Design | Creator | Links |", "|---|---|---|---|"]
    for d in rows:
        thumb = f'<a href="{t.media(d["m"])}"><img src="{t.media(d["th"])}" width="160" alt=""></a>'
        title = f"**{cell(d['t'])}**" + (" ▶︎ video" if d["v"] else "")
        if d.get("d"):
            title += f"<br><sub>{cell(d['d'])}</sub>"
        creator = f"[{cell(d['cr'])}]({d['cu']})" if d.get("cr") and d.get("cu") else cell(d.get("cr")) or "—"
        links = []
        if d.get("src"): links.append(f"[Original]({d['src']})")
        links.append(f"[File]({t.media(d['m'])})")
        out.append(f"| {thumb} | {title} | {creator} | {' · '.join(links)} |")
    return "\n".join(out)

def build(t):
    if os.path.isdir(t.out):
        shutil.rmtree(t.out)
    os.makedirs(t.out)
    by_sec = defaultdict(lambda: defaultdict(list))
    for d in designs:
        by_sec[d["s"]][d["c"] or "General"].append(d)
    sections = [s for s in SECTION_ORDER if s in by_sec] + sorted(set(by_sec) - set(SECTION_ORDER))

    index = ["# Catalogue", "",
             f"{len(designs):,} designs and {len(apps)} apps. Every entry credits its creator and links to the original post where one is known.", ""]
    repo = f"https://github.com/{REPO}/blob/main/" if t.wiki else "../"
    index += [f"Also browse by [tag]({repo}tags/README.md) or [creator]({repo}creators/README.md). "
              f"Scripts and AI agents should start with [AGENTS.md]({repo}AGENTS.md) and the JSON in [data/]({repo}data/README.md).", ""]
    sidebar = [f"**[Home]({t.page('Home') if t.wiki else 'README.md'})**", "", f"- [Apps]({t.page('Apps')})"]

    for s in sections:
        cats = sorted(by_sec[s].items(), key=lambda kv: (-len(kv[1]), kv[0]))
        total = sum(len(v) for _, v in cats)
        sec_page = slug(s)
        index += [f"## [{s}]({t.page(sec_page)}) · {total:,}", "",
                  " · ".join(f"[{c}]({t.page(slug(s, c))}) ({len(v)})" for c, v in cats), ""]
        sidebar.append(f"- [{s}]({t.page(sec_page)})")
        sec = [f"# {s}", "", f"{total:,} designs in {len(cats)} categories.", "",
               "| Category | Designs | Videos |", "|---|---:|---:|"]
        for c, rows in cats:
            rows.sort(key=lambda d: d["dt"], reverse=True)
            sec.append(f"| [{c}]({t.page(slug(s, c))}) | {len(rows)} | {sum(r['v'] for r in rows)} |")
            t.write(slug(s, c), "\n".join([
                f"# {s} › {c}", "",
                f"{len(rows)} designs, newest first. Click a preview for the full-size file. "
                f"[Back to {s}]({t.page(sec_page)})", "", design_table(t, rows)]))
        t.write(sec_page, "\n".join(sec))

    # Apps
    index += [f"## [Apps]({t.page('Apps')}) · {len(apps)}", "",
              f"Real product screens, {sum(len(a['sc']) for a in apps):,} in all.", ""]
    ap = ["# Apps", "", f"{len(apps)} apps, {sum(len(a['sc']) for a in apps):,} screens.", "",
          "| Preview | App | Screens |", "|---|---|---:|"]
    for a in sorted(apps, key=lambda a: a["n"].lower()):
        page = "App-" + slug(a["n"])
        ap.append(f'| <img src="{t.media(a["sc"][0]["m"])}" width="120" alt=""> | [{cell(a["n"])}]({t.page(page)}) | {len(a["sc"])} |')
        names = [page] + [f"{page}-{n}" for n in range(2, (len(a["sc"]) - 1) // SHOTS + 2)]
        for n, name in enumerate(names):
            chunk = a["sc"][n * SHOTS:(n + 1) * SHOTS]
            nav = (" · ".join(f"**{i + 1}**" if i == n else f"[{i + 1}]({t.page(nm)})" for i, nm in enumerate(names))
                   if len(names) > 1 else "")
            shots = ["| | |", "|---|---|"]
            for i in range(0, len(chunk), 2):
                pair = chunk[i:i + 2]
                shots.append("| " + " | ".join(
                    f'<a href="{t.media(s["m"])}"><img src="{t.media(s["m"])}" width="360" alt=""></a><br><sub>{cell(s["c"])}</sub>'
                    for s in pair) + (" | |" if len(pair) == 1 else " |"))
            head = f"Screens {n * SHOTS + 1}–{n * SHOTS + len(chunk)} of {len(a['sc'])}." if nav else f"{len(a['sc'])} screens."
            t.write(name, "\n".join([f"# {a['n']}", "", head, "",
                                     f"[Back to Apps]({t.page('Apps')})" + (f" · Page {nav}" if nav else ""), "", *shots,
                                     *(["", f"Page {nav}"] if nav else [])]))
    t.write("Apps", "\n".join(ap))

    if t.wiki:
        t.write("Home", "\n".join(index).replace("# Catalogue", "# UI Catalogue", 1))
        t.write("_Sidebar", "\n".join(sidebar + ["", f"- [Tags]({repo}tags/README.md)", f"- [Creators]({repo}creators/README.md)",
                                                  f"- [Data for AI agents]({repo}AGENTS.md)"]))
    else:
        t.write("README", "\n".join(index))

for target in (Target(os.path.join(ROOT, "catalogue"), False), Target(os.path.join(ROOT, "wiki"), True)):
    build(target)
    print(target.out, len(os.listdir(target.out)), "pages")
