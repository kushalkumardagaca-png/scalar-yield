# FINAL SCOPE — LOCKED

5 November 2026 · Scalar Yield

# 187,807 instruments · every page carries a price · ₹0

| Asset class | Instruments | Page contents |
|---|---:|---|
| Equities | **60,111** | Price + identity + 43 fields |
| ETFs | **17,989** | Price + 12 fields |
| Funds (US + India schemes) | **40,000** | NAV + 12 fields |
| Bonds — government | **40,000** | Price + 12 fields |
| Crypto | **20,000** | Price + 9 fields |
| Indices | **5,000** | Level + 8 fields |
| FX pairs | **4,589** | Rate + 7 fields |
| Commodities | **118** | Spot + 11 fields |
| **TOTAL** | **187,807** | |

| Deployment | |
|---|---|
| Cloudflare Pages projects | 10 of 100 free |
| URLs | 187,807 |
| Subdomain | scalar-yield.pages.dev |
| Domain required | No |
| Monthly cost | ₹0 |

## Dropped

- Corporate bonds (1,60,000) — identity-only pages, no free price feed
- Futures, options, structured products — excluded by the one-only rule

## Refresh tiers

| Tier | Interval | Covers |
|---|---|---|
| 1 Live | 10–60 s | price ticks, intraday charts (TradingView widget) |
| 2 Near-live | 30–60 s | metals, crypto, indices (bulk, edge-cached) |
| 3 Scheduled | 15 min – monthly | bhavcopy, AMFI NAV, news, World Bank (GitHub Actions) |
| 4 On load | 60 s | quote block, watchlist (own JSON) |

## Data fields

102 distinct fields · ~59 lakh rendered data points

## Free sources

NSE/BSE bhavcopy · AMFI NAVAll · SEC EDGAR XBRL · RBI/Fed/ECB/BoJ curves ·
World Bank Pink Sheet (CC BY 4.0) · EIA · USGS · metals.live · CoinGecko · Binance archive · TradingView widget