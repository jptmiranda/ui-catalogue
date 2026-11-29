# scripts/

Everything used to collect and rebuild this repo. Python 3 standard library only, no installs needed. Run from the repo root.

| Order | Script | Reads | Writes |
|---:|---|---|---|
| 1 | `crawl.py raw output` | sitemaps in `raw/` | `output/pages.jsonl` (resumable) |
| 2 | `flatten.py output` | `output/pages.jsonl` | `output/*.csv` |
| 3 | `download_media.py output/pages.jsonl media` | `output/pages.jsonl` | `media/` (resumable, skips existing) |
| 4 | `build_index.py .` | `output/*.csv` | `gallery/data.json` for the local gallery |
| 5 | `build_ai_index.py` | `output/*.csv` | `data/`, `media/**/meta.json`, `tags/`, `creators/` |
| 6 | `build_catalogue.py` | `gallery/data.json` | `catalogue/`, `wiki/` |

Publishing helpers:

| Script | Does |
|---|---|
| `commit_media_batches.sh` | Commits `media/` in ~900 MB batches |
| `push_each_commit.sh` | Pushes one commit at a time to stay under GitHub's 2 GB push limit |
| `publish_wiki.sh` | Rebuilds `wiki/` and pushes it to the GitHub wiki |

The crawl reads only public pages listed in the sitemaps, about 3 requests a second, and skips the `/api/` paths excluded by robots.txt.
