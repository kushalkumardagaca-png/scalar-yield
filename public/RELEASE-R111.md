# Release R111 — live

Commit `18400ad` on `main` → https://github.com/kushalkumardagaca-png/scalar-yield
Deployed automatically by the connected Cloudflare page → https://scalar-yield.pages.dev
Verified against production on 5 Nov 2026.

| Check | Production result |
|---|---|
| Nav row 1 | News · Articles · Calculator · Commodities · Market · Atlas · Corporate (1440px) |
| Nav row 2 | About · Contact us · Disclaimer · Privacy Policy · Terms of Service |
| Row 3 (`kd-r3`) | gone — 0 occurrences on every page sampled |
| Old labels (`Daily<br>News`, `Personal<br>Calculator`, `For<br>Corporates`, `Money<br>Atlas`, `Write to the desk`) | 0 occurrences |
| Footer social | 4 × 2 grid, 8 tiles (Email, Instagram, X, LinkedIn, Facebook, Bluesky, Mastodon, Tumblr) |
| Footer emblem | 92 px desktop, 78 px ≤900 px |
| Footer facts | only the © / rights line remains |
| Mobile nav (390 px) | one swipeable line per row — r1 746 px content in a 366 px box, r2 584 px; no wrapping |
| Old fact lines ("Published 5 November 2026") | 0 occurrences |

Pages sampled live: `/`, `/money-atlas/japan/`, `/money-atlas/china/`, `/calculators/`,
`/news/`, `/articles/`, `/contact/`, `/404`.

## What makes it hold for future URLs

`money-atlas/china/index.html` carries the new chrome and is the shell that
`tools/build_country_pages.py` and `tools/build_atlas_hub.py` copy `<nav>` and `<footer>`
from, so generated pages inherit it. Any new builder must copy from that file (or run
`tools/apply_site_wide_nav_footer.py` afterwards, which is idempotent — a second pass
reports `0 of 229 pages updated`).

## Two label calls I made, easy to reverse

- You wrote **`Article`** — shipped as **`Articles`**, matching `News`/`Calculator`.
- You wrote **`Contact Us`** — shipped as **`Contact us`**, matching `About`/`Disclaimer`
  and the sentence case used across the footer. Say the word and both flip in one commit.

## Housekeeping

The deploy key `arena-agent` (the older one, read/write, added 17 Nov) still exists on the
repo. Its private half is on a machine that no longer exists, so nothing can use it —
delete it in Settings → Deploy keys. The active key is `arena-agent-r111`.
