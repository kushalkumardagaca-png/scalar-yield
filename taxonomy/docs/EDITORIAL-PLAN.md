# EDITORIAL PLAN — 25 ARTICLES/DAY

5 November 2026 · Scalar Yield

---

# 1. THE NUMBERS

| Period | Articles |
|---|---:|
| Per day | **25** |
| Per week | 175 |
| Per month | ~760 |
| Per year | **9,125** |
| After 3 years | ~27,375 |

At 20,000 files per Pages project, articles occupy **their own shard by year 2**.

---

# 2. DAILY SPLIT — BY VERTICAL

| Vertical | What | Per day |
|---|---|---:|
| **Markets wrap — India** | Daily index close, breadth, top gainers/losers, FII/DII flows | 4 |
| **Company & earnings** | Results, guidance, corporate actions, filings | 4 |
| **Commodities** | Spot moves across 118, supply/demand events, inventory data | 3 |
| **Macro policy** | Central bank decisions across 15 economies, CPI, GDP, IIP | 3 |
| **International markets** | US/EU/Asia sessions, cross-market flows, global cues | 3 |
| **Bonds & FX** | G-sec yields, curve moves, currency levels, central bank reserves | 2 |
| **Crypto** | Price action, regulation, ETF flows, on-chain events | 2 |
| **Fintech** | Payments, lending, digital banking, regulation | 2 |
| **Industry / IPP** | Power, infrastructure, manufacturing, capex announcements | 2 |
| **TOTAL** | | **25** |

---

# 3. DAILY SPLIT — BY FORMAT

| Format | Length | Per day |
|---|---|---:|
| **News brief** | 150–300 words, facts + numbers + source | 10 |
| **Data analysis** | 400–700 words built on our own dataset | 7 |
| **Explainer** | 700–1,200 words, evergreen, instrument or concept | 4 |
| **Lists/rankings** | Derived from our data, updated on schedule | 2 |
| **Long-form** | 1,500+ words, weekly deep dive | 2 |
| **TOTAL** | | **25** |

---

# 4. DAILY SPLIT — BY GEOGRAPHY

| Region | Per day |
|---|---:|
| **India** | 10 |
| **US** | 5 |
| **EU/UK** | 3 |
| **Asia ex-India** | 3 |
| **Other top-15** | 2 |
| **Global/multi** | 2 |
| **TOTAL** | **25** |

---

# 5. WEEKLY RHYTHM

Not every day is the same. 25 is the **average**, not a fixed number.

| Day | Articles | Why |
|---|---:|---|
| Monday | 28 | Weekend news backlog, week-ahead previews |
| Tuesday | 26 | Earnings season peak |
| Wednesday | 25 | Standard |
| Thursday | 26 | Results + weekly data releases |
| Friday | 27 | Week wrap, F&O expiry (Thursday/Friday in India) |
| Saturday | 22 | Lighter — explainers, rankings |
| Sunday | 21 | Lightest — week-ahead, long-form |
| **Weekly total** | **175** | |

---

# 6. TIME-OF-DAY SCHEDULE (IST)

| Slot | Articles | Content |
|---|---:|---|
| 07:00 | 4 | Overnight US close, Asia open, commodity moves |
| 09:00 | 4 | India pre-open, global cues |
| 12:00 | 4 | Mid-session movers, macro data releases |
| 15:45 | 5 | India close, market wrap, top movers |
| 18:00 | 4 | US pre-market, company results |
| 21:00 | 4 | US session, commodity close, evening wrap |

---

# 7. WHERE ARTICLES LIVE

```
/news/                       hub
/news/markets/               vertical hub
/news/2026/11/05/{slug}/     article
/analysis/                   explanatory index
/analysis/{slug}/
```

Date-partitioned slugs keep shard boundaries clean: everything under `/news/2026/`
belongs to one route, everything under `/news/2027/` to the next.

---

# 8. THE QUALITY GATE — non-negotiable

25/day is 9,125/year. Google treats high-volume templated content as spam and
AdSense rejects sites built that way. Every article must pass:

| Gate | Rule |
|---|---|
| Unique angle | No two articles on the same event |
| Real data | Numbers from a cited source, not invented |
| Human-readable | No boilerplate paragraphs reused |
| Distinct title + description | 120–155 chars, unique |
| One `<h1>` | No exceptions |
| Source attribution | Named, linked |
| Author or editorial byline | Required by AdSense |

---

# 9. SUGGESTED RAMP

Publishing 25/day from day one, on a site with no history, is the fastest way to
be classified as low-value. Suggested:

| Month | Articles/day | Purpose |
|---|---:|---|
| 1 | 5 | Establish quality, get indexed |
| 2 | 10 | Build the vertical hubs |
| 3 | 15 | Expand coverage |
| 4+ | 25 | Full cadence |

---

# 10. WHAT NEEDS DECIDING

| # | Question |
|---|---|
| 1 | Is 25/day the target from day one, or the ramp in section 9? |
| 2 | Who writes — you, AI-assisted, or generated from data? |
| 3 | Are the 4 daily market wraps auto-generated from bhavcopy, or written? |
| 4 | Does the commodities vertical write about all 118, or only the day's movers? |
| 5 | Do articles carry a byline (needed for AdSense)? |