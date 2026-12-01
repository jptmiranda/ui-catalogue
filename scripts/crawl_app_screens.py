"""Fetches the full screen list of every app while signed in to pixlpin.

The public app pages stop at 20 screens. Signed in, the site loads the rest from:
  /api/apps/<slug>/screens          every screen: id, 480px image, size, caption
  /api/apps/<slug>/large?ids=a,b,…  full-size image links, up to 20 ids per call

Your session cookie is read from the PIXLPIN_COOKIE environment variable or from
the file .pixlpin-cookie in the repo root (gitignored). Paste the whole Cookie
header value from your browser's dev tools there. Never commit it.

Writes output/app_screens_full.json as it goes and skips finished apps when
re-run. It goes slowly and backs off on 429 (rate limited); if pixlpin keeps
refusing, it stops instead of hammering the site.

Full-size links are fetched only for web apps by default: mobile screens are
readable at 480px, desktop screenshots are not.

Usage:
  python3 scripts/crawl_app_screens.py            # 480px for mobile, full size for web
  python3 scripts/crawl_app_screens.py --small    # 480px for every app
  python3 scripts/crawl_app_screens.py --large    # full size for every app
  python3 scripts/crawl_app_screens.py --only 7-eleven
Then: python3 scripts/import_app_screens.py
"""
import csv, json, os, sys, time, urllib.error, urllib.request

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
P = lambda *a: os.path.join(ROOT, *a)
SITE = "https://pixlpin.com"
OUT = P("output/app_screens_full.json")
DELAY = 3.0          # seconds between requests
MAX_WAIT = 15 * 60   # give up when a single back-off would exceed this
UA = "Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/130 Safari/537.36"

args = sys.argv[1:]
small = "--small" in args
large_all = "--large" in args
only = args[args.index("--only") + 1] if "--only" in args else None

cookie = os.environ.get("PIXLPIN_COOKIE") or (open(P(".pixlpin-cookie")).read().strip() if os.path.exists(P(".pixlpin-cookie")) else "")
if not cookie:
    sys.exit("No cookie: set PIXLPIN_COOKIE or create .pixlpin-cookie with the Cookie header value.")
if cookie.lower().startswith("cookie:"):
    cookie = cookie.split(":", 1)[1].strip()

class RateLimited(Exception):
    pass

def get(path):
    wait = 30
    while True:
        time.sleep(DELAY)
        req = urllib.request.Request(SITE + path, headers={
            "User-Agent": UA, "Cookie": cookie, "Accept": "application/json",
            "Referer": SITE + "/apps"})
        try:
            with urllib.request.urlopen(req, timeout=60) as r:
                return json.load(r)
        except urllib.error.HTTPError as e:
            if e.code in (401, 403):
                sys.exit(f"{e.code} on {path}: the cookie is missing, expired or not signed in.")
            if e.code == 429 or e.code >= 500:
                ra = e.headers.get("Retry-After")
                w = int(ra) if ra and ra.isdigit() else wait
                if w > MAX_WAIT:
                    raise RateLimited(f"{e.code} on {path}, asked to wait {w}s")
                print(f"  {e.code}, waiting {w}s", flush=True)
                time.sleep(w)
                wait *= 2
                continue
            raise

done = json.load(open(OUT)) if os.path.exists(OUT) else {}
rows = list(csv.DictReader(open(P("output/apps.csv"))))
slugs = [r["url"].rstrip("/").split("/")[-1] for r in rows]
web = {s for s, r in zip(slugs, rows) if " Web UI" in (r["page_title"] or "")}
wants_large = lambda slug: not small and (large_all or slug in web)
if only:
    slugs = [only]

def save():
    with open(OUT + ".part", "w") as f:
        json.dump(done, f, ensure_ascii=False)
    os.replace(OUT + ".part", OUT)

def complete(slug, rows):
    return rows and (not wants_large(slug) or all(r[2] for r in rows))

try:
    for i, slug in enumerate(slugs, 1):
        if complete(slug, done.get(slug)):
            continue
        screens = get(f"/api/apps/{slug}/screens").get("screens", [])
        prev = {r[0]: r[2] for r in done.get(slug, [])}   # keep large links from an earlier partial run
        large = {k: SITE + "/" + v for k, v in prev.items() if v}
        if wants_large(slug):
            todo = [s["id"] for s in screens if s["id"] not in large]
            for j in range(0, len(todo), 20):
                large.update(get(f"/api/apps/{slug}/large?ids={','.join(todo[j:j + 20])}").get("large", {}))
        strip = lambda u: (u or "").replace(SITE + "/", "")
        done[slug] = [[s["id"], n, strip(large.get(s["id"])), strip(s["src"]), s.get("width"), s.get("height"),
                       s.get("alt") or "", s.get("terms") or []] for n, s in enumerate(screens, 1)]
        save()
        print(f"[{i}/{len(slugs)}] {slug}: {len(screens)} screens, {sum(bool(r[2]) for r in done[slug])} full-size", flush=True)
except RateLimited as e:
    save()
    sys.exit(f"Stopped, pixlpin is rate limiting: {e}. Progress is saved; re-run later to continue.")
print(f"finished: {len(done)} apps, {sum(len(v) for v in done.values())} screens")
