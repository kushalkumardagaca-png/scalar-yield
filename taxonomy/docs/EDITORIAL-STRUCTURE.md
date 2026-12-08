# EDITORIAL STRUCTURE — 10 GROUPS → 5 SECTIONS

5 November 2026 · Scalar Yield

**5 sections · 37 sub-verticals · 25 articles/day**

---

# 1. THE FIVE SECTIONS

| # | Section | What it covers | Sub-verticals | Articles/day |
|---|---|---|---:|---:|
| **A** | **Markets & Securities** | How securities are priced, traded and financed | 8 | **8** |
| **B** | **Commodities & Currencies** | Physical and currency markets | 7 | **5** |
| **C** | **Corporate & Private Capital** | Company-level financing and dealmaking | 7 | **4** |
| **D** | **Macro, Policy & Regulation** | Government, central banks and rule-makers | 7 | **4** |
| **E** | **Digital Finance & Personal Wealth** | Alternative assets and retail money | 8 | **4** |
| | **TOTAL** | | **37** | **25** |

---

# 2. THE MAPPING — which of your 10 goes where

| Your original group | Folds into |
|---|---|
| 1. Equities & Stock Markets | **A** Markets & Securities |
| 2. Fixed Income, Debt & Credit | **A** Markets & Securities |
| 3. Commodities & Natural Resources | **B** Commodities & Currencies |
| 4. Foreign Exchange & Currencies | **B** Commodities & Currencies |
| 5. Corporate Finance & Dealmaking | **C** Corporate & Private Capital |
| 6. Private Markets & Venture Capital | **C** Corporate & Private Capital |
| 7. Macroeconomics & Monetary Policy | **D** Macro, Policy & Regulation |
| 8. Financial Regulation & Legal | **D** Macro, Policy & Regulation |
| 9. Alternative Assets & Fintech | **E** Digital Finance & Personal Wealth |
| 10. Personal Finance & Retail Wealth | **E** Digital Finance & Personal Wealth |

**Why these pairings:**

| Section | Logic |
|---|---|
| A | Both are *traded securities* — one equity, one debt. Same actors, same exchange plumbing |
| B | Both are *price-of-things* markets driven by supply, geopolitics and central banks, not by company earnings |
| C | Both are *capital raising* — public and private. Same dealmakers, same valuation language |
| D | Both are *rule-makers*. Policy and regulation feed each other |
| E | Both are *new and retail-facing* money. Alternative assets sit beside consumer finance

---

# 3. ALL 37 SUB-VERTICALS, IN PLACE

## A. Markets & Securities — 8/day

**Equities & Stock Markets**

- Index & Benchmark Tracking
- Market Microstructure & Flows
- Derivatives & Options
- Small-Cap & Mid-Cap Equities

**Fixed Income, Debt & Credit**

- Sovereign Bonds & Yields
- Corporate Debt & Credit Spreads
- Credit Ratings & Defaults
- Money Markets

## B. Commodities & Currencies — 5/day

**Commodities & Natural Resources**

- Energy Markets
- Precious Metals
- Industrial & Base Metals
- Agricultural Commodities

**Foreign Exchange & Currencies**

- Spot & Forward Currency Pairs
- Central Bank FX Interventions
- Cross-Border Capital Flows

## C. Corporate & Private Capital — 4/day

**Corporate Finance & Dealmaking**

- Quarterly Earnings & Guidance
- Mergers, Acquisitions & Restructuring
- Primary Markets (IPOs & FPOs)
- Corporate Governance & Leadership

**Private Markets & Venture Capital**

- Venture Capital & Startup Funding
- Private Equity & Leveraged Buyouts
- Sovereign Wealth & Pension Funds

## D. Macro, Policy & Regulation — 4/day

**Macroeconomics & Monetary Policy**

- Monetary Policy & Central Banking
- Inflation & Price Indices
- Growth & Labor Statistics
- Fiscal Policy & Public Finance

**Financial Regulation & Legal**

- Market & Banking Regulators
- Taxation & Statutory Law
- White-Collar Crime & Enforcement

## E. Digital Finance & Personal Wealth — 4/day

**Alternative Assets & Fintech**

- Digital Assets & Web3
- Payments & Digital Infrastructure
- Insurtech, Wealthtech & Neobanks
- ESG & Climate Finance

**Personal Finance & Retail Wealth**

- Asset Management & Mutual Funds
- Retail Banking & Consumer Credit
- Insurance & Risk Protection
- Retirement & Estate Planning

---

# 4. DAILY ALLOCATION OF 25

| Section | /day | Share |
|---|---:|---:|
| A. Markets & Securities | **8** | 32% |
| B. Commodities & Currencies | **5** | 20% |
| C. Corporate & Private Capital | **4** | 16% |
| D. Macro, Policy & Regulation | **4** | 16% |
| E. Digital Finance & Personal Wealth | **4** | 16% |
| **TOTAL** | **25** | 100% |

---

# 5. WHICH SUB-VERTICALS PUBLISH DAILY

Not all 37 run every day. Daily ones follow market rhythm; the rest rotate.

| Section | Daily | Rotating (2–3×/week) |
|---|---|---|
| **A** | Equities: Index & Benchmark, Market Microstructure, Derivatives & Options | Debt: Sovereign Bonds, Money Markets | Small/Mid-Cap Equities, Corporate Debt Spreads, Credit Ratings |
| **B** | Energy, Precious Metals, FX Spot & Forwards | Industrial Metals, Agricultural, CB FX Interventions, Capital Flows |
| **C** | Quarterly Earnings, Primary Markets (IPOs) | M&A, Governance, VC Funding, PE, Sovereign Wealth |
| **D** | Monetary Policy, Inflation | Growth & Labor, Fiscal Policy, Regulators, Taxation, Enforcement |
| **E** | Digital Assets, Asset Management & Mutual Funds | Payments, Insurtech, ESG, Retail Banking, Insurance, Retirement |

---

# 6. WEEKLY OUTPUT BY SECTION

| Section | Mon | Tue | Wed | Thu | Fri | Sat | Sun | Week |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
| **A. Markets & Securities** | 9 | 9 | 8 | 9 | 9 | 7 | 6 | **57** |
| **B. Commodities & Currencies** | 5 | 5 | 5 | 5 | 5 | 4 | 4 | **33** |
| **C. Corporate & Private Capital** | 4 | 5 | 4 | 5 | 4 | 3 | 3 | **28** |
| **D. Macro, Policy & Regulation** | 5 | 4 | 4 | 4 | 5 | 4 | 4 | **30** |
| **E. Digital Finance & Personal W** | 5 | 4 | 4 | 4 | 4 | 4 | 4 | **29** |
| **TOTAL** | **28** | **27** | **25** | **27** | **27** | **22** | **21** | **177** |

---

# 7. THE TWO TAXONOMIES — keep them separate

This is the most common source of confusion. There are **two different structures**:

| | Instrument categories | Editorial verticals |
|---|---|---|
| Purpose | Browse the data | Browse the news |
| Count | 18 divisions / 104 categories | **5 sections / 40 sub-verticals** |
| Lives at | `/markets/{division}/{category}/` | `/news/{section}/{sub-vertical}/` |
| A page is | A list of instruments | A feed of articles |

They share the brand, not the URL tree. Do not merge them.

---

# 8. URL STRUCTURE

```
/news/
├── /markets-securities/
│   ├── /index-benchmarks/
│   ├── /market-flows/
│   ├── /derivatives/
│   └── /small-mid-cap/
├── /commodities-currencies/
│   ├── /energy/
│   ├── /precious-metals/
│   └── …
├── /corporate-capital/
├── /macro-policy/
└── /digital-personal/

/news/{section}/{sub-vertical}/{slug}/      article
```

Five clean top-level routes = five route shards if needed later.

---

# 9. WHY 5 AND NOT 10

| | 10 sections | **5 sections** |
|---|---|---|
| Top nav items | Too many for a header | **Fits a nav bar** |
| Articles per section/day | 2.5 avg — some get 1 | **4–8, enough to look alive** |
| Empty-looking sections | Likely | Unlikely |
| Shard boundaries | 10 | **5, cleaner** |
| Reader clarity | Overlapping categories | Clear separation |

At 25 articles/day, a 10-section nav means half your sections publish one article a day.
That reads as abandoned. Five sections at 4–8 a day reads as a publication.

---

# 10. NEXT DECISIONS

| # | Question |
|---|---|
| 1 | Accept the 5-section structure? |
| 2 | Section names — keep these, or shorter nav labels? (e.g. *Markets*, *Commodities*, *Companies*, *Policy*, *Wealth*) |
| 3 | Daily vs rotating split in section 5 — agree? |
| 4 | Ramp: 5 → 10 → 15 → 25 over four months, or straight to 25? |