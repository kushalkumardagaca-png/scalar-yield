# COUNTRY DESKS — TOP 10 ECONOMIES, EACH SEPARATE

5 November 2026 · Scalar Yield

No groups. Ten countries, ten independent desks.

---

# 1. THE TEN

| # | Country | GDP | News index |
|---|---|---:|---:|
| 1 | **United States** | $32.64T | 100 |
| 2 | **China** | $21.55T | 55 |
| 3 | **Germany** | $5.47T | 28 |
| 4 | **Japan** | $4.34T | 32 |
| 5 | **United Kingdom** | $4.27T | 35 |
| 6 | **India** | $4.06T | 24 |
| 7 | **France** | $3.55T | 18 |
| 8 | **Russia** | $2.86T | 12 |
| 9 | **Italy** | $2.70T | 10 |
| 10 | **Brazil** | $2.65T | 12 |
| | **TOTAL** | **$84.09T** | **326** |

**Dropped from the previous 15:** Canada ($2.49T), South Korea ($2.25T), Mexico ($2.18T), Australia ($2.11T), Spain ($2.09T).

---

# 2. THE ARITHMETIC PROBLEM — 25 ÷ 10

**25 articles ÷ 10 countries = 2.5 per country per day.**

That does not divide. Three ways out:

## Option A — 30 articles/day, 3 per country

Cleanest. Every desk files exactly 3 items daily. 210/week.

| Country | Articles/day |
|---|---:|
| All ten | **3 each** |
| **TOTAL** | **30** |

✅ Perfectly equal
⚠️ Requires raising the daily target from 25 to 30

## Option B — 25/day, rotating 2 and 3

Five countries get 3, five get 2. Rotate daily so the week balances.

| Day | Countries on 3 |
|---|---|
| Mon | US, China, Germany, Japan, UK |
| Tue | India, France, Russia, Italy, Brazil |
| Wed | US, China, Germany, Japan, UK |
| Thu | India, France, Russia, Italy, Brazil |
| Fri | US, China, Germany, Japan, UK |
| Sat | India, France, Russia, Italy, Brazil |
| Sun | US, China, Germany, Japan, UK |

Weekly: US desk files 21, India desk files 14. ✅ 175/week total, ⚠️ unequal per desk.

## Option C — 25/day, proportional to news volume

| Country | Index | Articles/day |
|---|---:|---:|
| United States | 100 | **8** |
| China | 55 | **4** |
| United Kingdom | 35 | **3** |
| Japan | 32 | **2** |
| Germany | 28 | **2** |
| India | 24 | **2** |
| France | 18 | **1** |
| Russia | 12 | **1** |
| Italy | 10 | **1** |
| Brazil | 12 | **1** |
| **TOTAL** | 326 | **25** |

⚠️ Italy, Brazil, Russia, France get **1 article a day**. A country page with one new story daily reads as neglected.

---

# 3. RECOMMENDATION

**Option A — go to 30 articles/day, 3 per country.**

| Reason | Detail |
|---|---|
| Exact equality | 3 · 3 · 3 · 3 · 3 · 3 · 3 · 3 · 3 · 3 |
| No neglected pages | Every country page gets 3 new stories daily |
| Clean week | 210 articles, 21 per country |
| Simple to plan | One quota rule, no rotation table to break |
| Cost of the change | +5 articles/day, +1,825/year |

**The difference between 25 and 30 is small. The difference between "some countries get 1 a day" and "every country gets 3" is the difference between a publication and a site with dead sections.**

---

# 4. URL STRUCTURE — NO GROUP LAYER

```
/world/                              all ten countries
/world/united-states/                country hub
/world/united-states/macro-policy/   country × section
/world/china/
/world/germany/
/world/japan/
/world/united-kingdom/
/world/india/
/world/france/
/world/russia/
/world/italy/
/world/brazil/
```

---

# 5. PAGE COUNT

| Page type | Count |
|---|---:|
| World hub | 1 |
| Country hubs | 10 |
| Country × section (10 × 5) | 50 |
| **Added** | **61** |

**New total: 1,88,571 + 61 = 1,88,632 pages**

*(Previous 95-page figure dropped — no group hubs, no country×group pages.)*

---

# 6. THE TWO AXES

| Axis | Question | Count |
|---|---|---|
| Topic sections A–E | *What is the story about?* | 5 sections / 37 sub-verticals |
| Country desks | *Where is it happening?* | **10 countries** |

Every article carries both:

```
/news/macro-policy/inflation/{slug}/
      + country=india
```

---

# 7. ONE INCONSISTENCY TO RESOLVE

| Document | Says |
|---|---|
| `FINAL-SCOPE.md` | instruments cover the **top 15** economies |
| This document | news covers the **top 10** economies |

Two options:

| | Effect |
|---|---|
| **Keep 15 for instruments, 10 for news** | Data coverage stays broad; editorial stays focused. Legitimate split — you list a Spanish bond but don't write a Spain desk |
| **Narrow both to 10** | Consistent everywhere. Loses Canada, South Korea, Mexico, Australia, Spain from instrument coverage — roughly 8,000–9,000 instruments |

**Recommendation: keep 15 for instruments, 10 for news.** Listing a security and staffing a news desk are different commitments.

---

# 8. DECISIONS

| # | Question |
|---|---|
| 1 | Option A (30/day, 3 each) · B (25/day rotating) · or C (25/day proportional)? |
| 2 | Confirm the ten: US, China, Germany, Japan, UK, India, France, Russia, Italy, Brazil? |
| 3 | Instruments stay at 15 economies while news is 10 — agree? |
| 4 | Add the 61 world/country pages to the inventory? |
