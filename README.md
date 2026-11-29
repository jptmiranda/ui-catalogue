# UI Catalogue

**5,627 designs and 192 apps. Free, credited and in the open.**

This is a full mirror of the design catalogue sold by [pixlpin.com](https://pixlpin.com): sites, UI elements, motion, graphics, ads and real app screens, with every image and video file included.

## Why this exists

Pixlpin was announced as a paid product ([announcement on Reddit](https://www.reddit.com/r/ClaudeDesign/comments/1y7y1y9/66000_real_app_screens_mcp_so_claude_stops/)) built on work that other companies and creators made. In my view, a catalogue made from other people's work shouldn't be sold as if it were original, so here is the whole thing for free.

Nothing in here is mine or pixlpin's. Every design belongs to its creator, and every app screen belongs to the company that makes the app. Wherever the creator and the original post are known, the catalogue links to them. Please credit them, not this repo.

If you made something in here and want it removed, [open an issue](https://github.com/Danil0v3s/ui-catalogue/issues) and it will come out.

## Browse

| | |
|---|---|
| **[Catalogue](catalogue/README.md)** | Markdown pages by section and category, with previews, creators and source links |
| **[Wiki](https://github.com/Danil0v3s/ui-catalogue/wiki)** | The same catalogue as a wiki, with a sidebar |
| **Local gallery** | Searchable, filterable grid with a video player (see below) |

| Section | Designs |
|---|---:|
| [Sites](catalogue/Sites.md) | 2,129 |
| [UI Elements](catalogue/UI-Elements.md) | 1,644 |
| [Graphic](catalogue/Graphic.md) | 566 |
| [Motion](catalogue/Motion.md) | 520 |
| [Apps & Screenshots](catalogue/Apps-and-Screenshots.md) | 469 |
| [Ads](catalogue/Ads.md) | 299 |
| [Apps](catalogue/Apps.md) | 192 apps, 3,840 screens |

### Local gallery

```bash
git clone https://github.com/Danil0v3s/ui-catalogue.git
cd ui-catalogue
python3 -m http.server 8765
```

Then open http://localhost:8765. You can search by title, creator or keyword, filter by section, category or video only, and use the arrow keys in the detail view.

The full clone is about 15 GB, almost all of it video. To skip the videos and get everything else (around 1 GB):

```bash
git clone --filter=blob:none --sparse https://github.com/Danil0v3s/ui-catalogue.git
cd ui-catalogue
git sparse-checkout set --no-cone '/*' '!*.mp4' '!*.webm'
```

## What's in the repo

```
media/            13,991 images (WebP) and videos (MP4/WebM), by pixlpin's design and app IDs
output/           the data
  designs.csv       title, description, category, creator, source, keywords, media URLs, date
  apps.csv          app name and page
  app_screens.csv   20 screens per app with captions
  hubs.csv          category and listing pages
  pages.jsonl       raw structured data from all 6,707 pages
catalogue/        the Markdown catalogue
gallery/data.json index used by the local gallery
index.html        the local gallery
raw/              sitemaps the crawl started from
scripts/          everything used to build this
```

## Rebuilding it

All of it comes from pixlpin's public pages and sitemaps. Nothing was taken from logged-in areas or the `/api/` paths their robots.txt excludes.

```bash
python3 scripts/crawl.py raw output            # fetch every sitemap page (resumable)
python3 scripts/flatten.py output              # pages.jsonl -> CSVs
python3 scripts/download_media.py output/pages.jsonl media   # images and videos (resumable)
python3 scripts/build_index.py .               # CSVs -> gallery/data.json
python3 scripts/build_catalogue.py             # data.json -> catalogue/ and wiki/
```

App pages only include their first 20 screens without logging in, so that's what's here for each app.
