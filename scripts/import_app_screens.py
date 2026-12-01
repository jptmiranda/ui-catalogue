"""Rewrites output/app_screens.csv from a full screen dump taken while signed in.

The public app pages only list the first 20 screens. The full lists come from
pixlpin's signed-in endpoints (/api/apps/<slug>/screens and /large), which were
read from a logged-in browser tab and saved as output/app_screens_full.json:

  {slug: [[screen_id, position, large_path, small_path, width, height, caption, term_ids], ...]}

Paths are relative to https://pixlpin.com/. The large image is used when there is one.

Usage: python3 scripts/import_app_screens.py
Then:  python3 scripts/download_media.py output/app_screens.csv media
"""
import csv, json, os

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
P = lambda *a: os.path.join(ROOT, *a)
SITE = "https://pixlpin.com/"

full = json.load(open(P("output/app_screens_full.json")))
apps = {r["url"].rstrip("/").split("/")[-1]: r for r in csv.DictReader(open(P("output/apps.csv")))}

rows, missing = [], []
for slug, app in apps.items():
    screens = full.get(slug)
    if not screens:
        missing.append(slug)
        continue
    for sid, pos, lg, sm, w, h, caption, terms in screens:
        rows.append({"app": app["name"], "app_url": app["url"], "position": pos,
                     "caption": caption or "", "image_url": SITE + (lg or sm)})

if missing:
    # keep the public first-20 rows for apps the dump doesn't cover
    for r in csv.DictReader(open(P("output/app_screens.csv"))):
        if r["app_url"].rstrip("/").split("/")[-1] in missing:
            rows.append(r)

with open(P("output/app_screens.csv"), "w", newline="") as f:
    w = csv.DictWriter(f, fieldnames=["app", "app_url", "position", "caption", "image_url"])
    w.writeheader()
    w.writerows(rows)
print(f"{len(rows)} screens for {len(apps) - len(missing)} apps; {len(missing)} apps kept from the public pages: {missing}")
