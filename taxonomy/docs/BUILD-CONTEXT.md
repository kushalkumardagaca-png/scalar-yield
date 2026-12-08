# BUILD CONTEXT — read this first

Companion to `FINAL-SCOPE.md`. Everything needed to generate the site.

## Instrument count — LOCKED
**1,87,807 instruments.** Every page carries a price.
Corporate bonds dropped (no free price feed). Futures/options/structured dropped by the one-only rule.

| Class | Count | Data file |
|---|---:|---|
| Equities | 60,111 | bhavcopy + EDGAR + exchange lists |
| ETFs | 17,989 | Twelve Data / EODHD lists |
| Funds (US + India) | 40,000 | AMFI NAVAll, SEC N-PORT |
| Govt bonds | 40,000 | RBI / Fed / ECB / BoJ curves |
| Crypto | 20,000 | CoinGecko |
| Indices | 5,000 | provider pages |
| FX pairs | 4,589 | FBIL / ECB / Fed |
| Commodities | 118 | `commodities-master.json` |

## Deployment
- Cloudflare Pages, static, `scalar-yield.pages.dev` (live)
- 10 projects at 20,000 files each; free limit is 100 projects
- **No domain required.** Domain deferred.
- `run_worker_first` stays OFF — static requests free & unlimited
- Repo: `github.com/kushalkumardagaca-png/scalar-yield`, branch `main`
- Every push to main auto-redeploys. Deploy command: `npx wrangler deploy` (or Pages build with empty build command, output `public`)

## Brand — locked, do not redesign
- Palette: cream `#F8F0E3` · off-white `#FFFDF8` · ink `#241610` · terracotta `#BC5B33` · deep terracotta `#9C4522` · tan `#E8D5B8` · muted brown `#7A6A58`
- Fonts: Playfair Display (display, 700) + Inter (text, 700 for labels)
- Tagline: **ANALYSE · CAPITALISE · MAXIMISE** — bold 700, large. Never shrink.
- Logo: `brand/final/emblem-transparent.png` (687×621) — the r4 bar-graph + terracotta dollar coin. Never regenerate.
- Icons: `brand/final/icon-*.png`, `favicon.ico`
- Wordmark: Playfair 700, "SCALAR " ink + "YIELD" terracotta, letter-spacing .04–.055em

## Page structure — one URL per instrument
Tabs are anchors, not pages. `/i/{isin-or-slug}/`
Sections: market strip → header → price block → chart → meters → technicals → financials → ownership → peers → news → related → sources

## Fields — 102 total
- Equity **43**: price, change, OHLC, 52w, volume, delivery %, mkt cap, P/E, EPS, div yield, 6 charts, ~100 technicals, 4 meters, 10y financials, shareholding, peers, news
- Fund/ETF **12**: NAV, returns 1M–5Y, AUM, expense ratio, holdings, risk ratios
- Bond **12**: ISIN, issuer, coupon, maturity, YTM, rating, curve position
- Commodity **11**: spot, change, 1960–2026 history, grade spec, producers, reserves
- Crypto **9**: price, 1h/24h/7d/30d, mkt cap, FDV, rank, supply
- Index **8**: level, OHLC, constituents, weights, P/E, returns
- FX **7**: reference rate, cross table, history

## Refresh tiers
| Tier | Interval | Mechanism |
|---|---|---|
| 1 Live | 10–60 s | TradingView free widget (their licence covers it) |
| 2 Near-live | 30–60 s | metals.live, CoinGecko, index bulk — one call each, edge-cached |
| 3 Scheduled | 15 min – monthly | GitHub Actions cron → JSON → push → redeploy |
| 4 On load | 60 s | own JSON fetched from own domain |

⚠️ Never poll a free API per instrument. Bulk only. GitHub Actions for cron, not Workers cron (10 ms CPU limit).
⚠️ Never render pages per-request — every URL must be a pre-built file. This is what keeps it free.

## Free sources
NSE/BSE bhavcopy (redistribution licensed — check before public display) · AMFI `NAVAll.txt` · SEC EDGAR XBRL · RBI/Fed/ECB/BoJ curves · World Bank Pink Sheet (CC BY 4.0) · EIA · USGS (public domain) · metals.live (no key <30k req/mo) · CoinGecko · Binance archive · TradingView widget · OpenFIGI (identity, no cap) · ESMA FIRDS · GLEIF

## Rules that must not be broken
1. One security = one page. NVIDIA = 1 stock + 13 bonds + 8 ADRs = 22 instruments, not 275.
2. Fund Regular/Direct/IDCW/Growth plans = 1 scheme.
3. Gold = 1. Silver = 1. Crude = 1. No futures contracts.
4. Every number carries a timestamp and source attribution.
5. Live/EOD/Delayed badge on every price.
6. No thin templated pages — per-instrument differentiation required or AdSense rejects.
7. Every category gets its own URL; every URL must be a static file.

## Contact
`scalaryield.official@gmail.com`
