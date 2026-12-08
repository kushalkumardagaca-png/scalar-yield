# SCALAR YIELD — MASTER TAXONOMY

The single source of truth for every category on the site. Recovered from the workspace archive on 5 November 2026 and committed to the repository so it cannot be lost again.

**Two separate taxonomies, deliberately not merged:**

| | Instrument categories | Editorial categories |
|---|---|---|
| Purpose | browse the data | browse the writing |
| Count | 12 classes · 59 category pages | 5 sections · 37 sub-verticals |
| Lives at | `/markets/{class}/{category}/` | `/news/{section}/{sub-vertical}/` |
| A page is | a list of instruments | a feed of articles |

---

# PART 1 — INSTRUMENT CATEGORIES

## 1.1 The 12 class hubs

| # | Class hub | Instruments |
|---|---|---:|
| C1 | Equities | 60,111 |
| C2 | Government bonds | 40,000 |
| C3 | Mutual funds | 34,220 |
| C4 | Crypto spot | 20,000 |
| C5 | ETFs | 17,989 |
| C6 | Market indices | 5,000 |
| C7 | FX pairs | 4,589 |
| C8 | Index funds | 3,890 |
| C9 | Depositary receipts | 2,412 |
| C10 | Other funds | 1,890 |
| C11 | REITs | 896 |
| C12 | Spot commodities | 118 |
| | **Subtotal** | **187,807** |

Two of those sit inside others as well as standing alone: depositary receipts and REITs are counted inside Equities (2,412 and 896), and mutual funds, index funds and other funds are the three parts of the 40,000 fund pages.

## 1.2 The 59 category pages

Each row is one page with its filter tabs embedded on the same URL.

| # | Category page | Tabs |
|---|---|---:|
| P1 | Equity stocks — Country and region | 16 |
| P2 | Equity stocks — Exchange and venue | 12 |
| P3 | Equity stocks — Sector and industry | 10 |
| P4 | Equity stocks — Market capitalization | 5 |
| P5 | Equity stocks — Share class | 3 |
| P6 | Depositary receipts — Underlying country | 5 |
| P7 | Depositary receipts — Receipt program and type | 3 |
| P8 | Depositary receipts — Issuer and underlying security | 4 |
| P9 | Bonds and fixed income — Issuer type | 2 |
| P10 | Bonds and fixed income — Country and region | 5 |
| P11 | Bonds and fixed income — Maturity and duration | 4 |
| P12 | Bonds and fixed income — Currency | 2 |
| P13 | Market indices — Country and region | 16 |
| P14 | Market indices — Market scope | 5 |
| P15 | Market indices — Asset class | 5 |
| P16 | Market indices — Index provider and family | 7 |
| P17 | Exchange-traded funds (ETFs) — Asset class | 5 |
| P18 | Exchange-traded funds (ETFs) — Country and region | 5 |
| P19 | Exchange-traded funds (ETFs) — Sector and theme | 4 |
| P20 | Exchange-traded funds (ETFs) — Tracked benchmark | 4 |
| P21 | Exchange-traded funds (ETFs) — Investment strategy | 4 |
| P22 | Exchange-traded funds (ETFs) — Distribution and structure | 3 |
| P23 | Index funds — Country and region | 5 |
| P24 | Index funds — Asset class | 4 |
| P25 | Index funds — Market-cap segment | 4 |
| P26 | Index funds — Tracked benchmark | 4 |
| P27 | Mutual funds — Asset class | 4 |
| P28 | Mutual funds — Equity style and market cap | 5 |
| P29 | Mutual funds — Debt duration and risk | 4 |
| P30 | Mutual funds — Country and region | 5 |
| P31 | Mutual funds — Sector and theme | 4 |
| P32 | Mutual funds — Tax-saving and goal-based | 3 |
| P33 | Mutual funds — Management style | 3 |
| P34 | Other funds — Fund type | 3 |
| P35 | Other funds — Asset class | 4 |
| P36 | Other funds — Country and region | 5 |
| P37 | Other funds — Strategy and theme | 4 |
| P38 | Commodities — Precious metals and gemstones | 5 |
| P39 | Commodities — Base and industrial metals | 6 |
| P40 | Commodities — Minerals and elements | 5 |
| P41 | Commodities — Gas and chemical futures | 3 |
| P42 | Commodities — Energy and fuels | 6 |
| P43 | Commodities — Grains and oilseeds | 6 |
| P44 | Commodities — Fibres and soft commodities | 4 |
| P45 | Commodities — Livestock | 3 |
| P46 | Commodities — Forestry and building materials | 1 |
| P47 | Currencies and foreign exchange — Base currency | 5 |
| P48 | Currencies and foreign exchange — Quote currency | 5 |
| P49 | Currencies and foreign exchange — Provider and venue | 4 |
| P50 | Cryptocurrency spot markets — Major coins and networks | 3 |
| P51 | Cryptocurrency spot markets — Stablecoins | 3 |
| P52 | Cryptocurrency spot markets — Decentralized finance | 3 |
| P53 | Cryptocurrency spot markets — Layer 2 and scaling | 3 |
| P54 | Cryptocurrency spot markets — Exchange tokens | 3 |
| P55 | Cryptocurrency spot markets — Infrastructure and oracles | 3 |
| P56 | Cryptocurrency spot markets — Gaming, payments, and other themes | 3 |
| P57 | Cryptocurrency spot markets — Quote currency and venue | 4 |
| P58 | REITs and listed real estate — Country and region | 5 |
| P59 | REITs and listed real estate — Property sector | 4 |

**Dropped — 12 pages, 277 filter tabs absorbed into the pages above:**

| Rejected page | Why |
|---|---|
| Equity stocks — Listing and primary status | Near-duplicate of Share class; 'Other supported listings' is meaningless |
| Depositary receipts — Exchange and venue | Duplicates Receipt program; only 2,412 DRs total |
| Bonds and fixed income — Credit quality | Single lane of text-matches; ratings not normalised |
| Bonds and fixed income — Coupon and structure | Text-match lanes, not real categories |
| Market indices — Index construction and format | Identical lanes to Market scope — pure duplicate |
| Index funds — Fund wrapper | Duplicates Other funds → Fund type |
| Other funds — Provider subtype | Duplicates Fund type (ETF / Mutual / Closed-end) |
| Currencies and foreign exchange — Major, minor, and emerging pairs | Synthetic, CFD, spread-bet lanes — violates spot-only rule |
| Currencies and foreign exchange — Country and region | Duplicates Base currency lanes |
| REITs and listed real estate — REIT structure | One lane literally says 'structure not normalised' |
| REITs and listed real estate — Market capitalization | Single junk lane 'Reported market-cap data' |
| REITs and listed real estate — Exchange and venue | 896 REITs across 5 venues — too thin |

## 1.3 The 18 divisions — the wider map

The instrument tree in full, including classes excluded from live scope. Source: `instrument-categories.json`.

**Equity stocks** — Country and region · Exchange and venue · Sector and industry · Market capitalization · Share class · Listing and primary status

**Depositary receipts** — Underlying country · Receipt program and type · Exchange and venue · Issuer and underlying security

**Bonds and fixed income** — Issuer type · Country and region · Maturity and duration · Credit quality · Coupon and structure · Currency

**Market indices** — Country and region · Market scope · Asset class · Index construction and format · Index provider and family

**Exchange-traded funds (ETFs)** — Asset class · Country and region · Sector and theme · Tracked benchmark · Investment strategy · Distribution and structure

**Index funds** — Country and region · Asset class · Market-cap segment · Tracked benchmark · Fund wrapper

**Mutual funds** — Asset class · Equity style and market cap · Debt duration and risk · Country and region · Sector and theme · Tax-saving and goal-based · Management style

**Other funds** — Fund type · Asset class · Country and region · Strategy and theme · Provider subtype

**Futures** — Underlying asset class · Contract family · Country and exchange · Expiry and tenor · Settlement and delivery · Reported activity

**Options** — Underlying asset · Call and put · Expiry · Strike and moneyness · Country and exchange · Exercise style

**Commodities** — Precious metals and gemstones · Base and industrial metals · Minerals and elements · Gas and chemical futures · Energy and fuels · Grains and oilseeds · Fibres and soft commodities · Livestock · Forestry and building materials

**Currencies and foreign exchange** — Base currency · Quote currency · Major, minor, and emerging pairs · Country and region · Provider and venue

**Cryptocurrency spot markets** — Major coins and networks · Stablecoins · Decentralized finance · Layer 2 and scaling · Exchange tokens · Infrastructure and oracles · Gaming, payments, and other themes · Quote currency and venue

**Crypto derivatives** — Crypto futures · Perpetual contracts · Crypto options · Underlying crypto asset · Exchange and venue

**Economic indicators** — Growth and GDP · Inflation and prices · Employment and labour · Rates and monetary policy · Trade and external accounts · Fiscal and public debt · Production, housing, and sentiment

**Structured products** — Capital protection · Leveraged and inverse · Notes and warrants · Underlying asset · Issuer and maturity

**REITs and listed real estate** — Country and region · Property sector · REIT structure · Market capitalization · Exchange and venue

**Other and not-yet-classified instruments** — Provider instrument type · Provider subtype · Country and region · Exchange and venue

Excluded from the live 187,807 by the spot-only rule: futures, options, crypto derivatives, structured products, and corporate bonds (1,60,000 identity-only pages).

---

# PART 2 — EDITORIAL CATEGORIES

## 2.1 The 5 sections · 37 sub-verticals

### A. Markets & Securities — 8 sub-verticals · 8 articles a day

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

### B. Commodities & Currencies — 7 sub-verticals · 5 articles a day

**Commodities & Natural Resources**
- Energy Markets
- Precious Metals
- Industrial & Base Metals
- Agricultural Commodities

**Foreign Exchange & Currencies**
- Spot & Forward Currency Pairs
- Central Bank FX Interventions
- Cross-Border Capital Flows

### C. Corporate & Private Capital — 7 sub-verticals · 4 articles a day

**Corporate Finance & Dealmaking**
- Quarterly Earnings & Guidance
- Mergers, Acquisitions & Restructuring
- Primary Markets (IPOs & FPOs)
- Corporate Governance & Leadership

**Private Markets & Venture Capital**
- Venture Capital & Startup Funding
- Private Equity & Leveraged Buyouts
- Sovereign Wealth & Pension Funds

### D. Macro, Policy & Regulation — 7 sub-verticals · 4 articles a day

**Macroeconomics & Monetary Policy**
- Monetary Policy & Central Banking
- Inflation & Price Indices
- Growth & Labor Statistics
- Fiscal Policy & Public Finance

**Financial Regulation & Legal**
- Market & Banking Regulators
- Taxation & Statutory Law
- White-Collar Crime & Enforcement

### E. Digital Finance & Personal Wealth — 8 sub-verticals · 4 articles a day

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

## 2.2 The daily file — 26 pieces

| Slot | Per day | What it is |
|---|---:|---|
| **Global wrap** | 1 | The day in one page — what moved, what did not |
| **Country notes** | 10 | One per economy with a desk |
| **Category explainers** | 5 | How an asset class works |
| **Evergreen** | 5 | Concepts that do not expire |
| **Trending** | 5 | What readers are actually looking up |
| **Total** | **26** | |

The editorial plan and the page census both carry 26, not 25 — 1 + 10 + 5 + 5 + 5. Twenty-six is the standing daily figure.

## 2.3 Evergreen categories

The subjects the evergreen file is built on. Every one is arithmetic that does not go stale; a page is rewritten only when the maths changes.

| # | Evergreen category | What it covers |
|---|---|---|
| E1 | Compounding | Rule of 72, doubling time, where the rule breaks |
| E2 | Fees | Expense ratios, commission drag, total cost of ownership |
| E3 | Inflation | Nominal versus real, index construction, purchasing power |
| E4 | Debt | Avalanche versus snowball, amortisation, effective rate |
| E5 | Bonds & duration | Price sensitivity, yield curves, credit spreads |
| E6 | Funds & ETFs | Tracking difference, NAV versus price, wrapper types |
| E7 | Crypto spot | Spot versus perpetual, custody, on-chain basics |
| E8 | Currency | Carry trade, purchasing power parity, reserves |
| E9 | Household maths | Emergency fund, savings rate, insurance cover |

## 2.4 Trending categories

Not a fixed taxonomy. A ranked list rebuilt from live search demand every twenty-four hours, capped at five items, never sponsored. Each trending piece still files under one of the 37 permanent sub-verticals, so nothing exists only inside the trending list.

---

# PART 3 — COMMODITIES

## 3.1 The 118 series in 13 groups

| Group | Series | Names |
|---|---:|---|
| Precious metals | 8 | Gold, Silver, Platinum, Palladium, Rhodium, Iridium, Ruthenium, Osmium |
| Base metals | 11 | Copper, Aluminium, Zinc, Lead, Nickel, Tin, Iron ore, Steel rebar, Molybdenum, Cobalt, Aluminium alloy |
| Battery metals | 5 | Lithium carbonate, Uranium, Manganese, Graphite (flake), Vanadium pentoxide |
| Minor metals | 20 | Gallium, Germanium, Indium, Tellurium, Antimony, Bismuth, Cadmium, Mercury, Selenium, Magnesium, Titanium sponge, Tungsten (APT), Zirconium, Hafnium, Rhenium, Tantalum, Niobium, Chromium, Beryllium, Arsenic |
| Rare earths | 10 | Neodymium oxide, Praseodymium oxide, Dysprosium oxide, Terbium oxide, Lanthanum oxide, Cerium oxide, Samarium oxide, Europium oxide, Gadolinium oxide, Yttrium oxide |
| Energy | 15 | Crude oil — Brent, Crude oil — WTI, Crude oil — Dubai, Crude oil — Urals, Natural gas — Henry Hub, Natural gas — TTF Europe, LNG — Japan/Korea (JKM), Coal — Australia, Coal — South Africa, Coal — Colombia, Gasoline (RBOB), Diesel, Heating oil, Propane, Ethanol |
| Grains | 9 | Wheat — US HRW, Wheat — US SRW, Maize (corn), Rice — Thailand 5%, Rice — Thailand 25%, Rice — Thailand A1, Rice — Vietnam 5%, Barley, Sorghum |
| Oilseeds | 10 | Soybeans, Soybean meal, Soybean oil, Palm oil, Palm-kernel oil, Coconut oil, Groundnut oil, Groundnuts, Sunflower oil, Rapeseed oil |
| Softs | 11 | Cocoa, Coffee — Arabica, Coffee — Robusta, Tea — Colombo, Tea — Kolkata, Tea — Mombasa, Tea — average, Sugar — world, Sugar — EU, Cotton, Rubber (TSR20) |
| Livestock & food | 8 | Beef, Chicken, Lamb, Shrimp (Mexico), Fish meal, Bananas — EU, Bananas — US, Oranges |
| Fertilizers | 5 | Urea — Eastern Europe, DAP, TSP, Phosphate rock, Potassium chloride |
| Timber | 5 | Logs — Africa, Logs — SE Asia, Sawnwood — Africa, Sawnwood — SE Asia, Plywood |
| Other | 1 | Tobacco |
| **Total** | **118** | |

## 3.2 The nine commodity pages

Precious metals & gemstones (5 tabs) · Base & industrial metals (6) · Minerals & elements (5) · Gas & chemical futures (3) · Energy & fuels (6) · Grains & oilseeds (6) · Fibres & soft commodities (4) · Livestock (3) · Forestry & building materials (1).

---

# PART 4 — COUNTRIES, CALCULATORS, LEGAL

## 4.1 Country desks — 10, atlas — 15

News desks: United States · China · Germany · Japan · United Kingdom · India · France · Russia · Italy · Brazil.

Money Atlas carries 15 economies; the five without a news desk are atlas-only. The page inventory plans 186 country pages in the atlas — the wide layer of the same idea.

## 4.2 Calculators — 27

Personal: EMI & loan maths · SIP & retirement · Budget & emergency fund · Tax and take-home. Corporate: break-even & margins · NPV, IRR & valuation. The full 27 to be rebuilt when the calculator hub is drafted.

## 4.3 Legal — 5 plus sitemap

About Us · Contact Us · Financial Disclaimer · Privacy Policy · Terms & Conditions · Sitemap.

