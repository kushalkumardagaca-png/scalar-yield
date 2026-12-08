# PAGE INVENTORY

**188,571 pages total.** Locked scope. 5 November 2026

---

# 1. BY CATEGORY

| What | Pages | Template |
|---|---:|---|
| **Instrument pages** | **187,807** | 8 templates |

Breakdown:

| Class | Pages |
|---|---:|
| Equities | 60,111 |
| ETFs | 17,989 |
| Funds | 40,000 |
| Govt bonds | 40,000 |
| Crypto | 20,000 |
| Indices | 5,000 |
| FX pairs | 4,589 |
| Commodities | 118 |

---

# 2. SUPPORTING PAGES

| What | Pages | Template |
|---|---:|---|
| Market hub | 1 | 1 |
| Division pages | 18 | 1 template |
| Category pages | 104 | 1 template |
| Lane pages | 412 | same as category |
| Homepage | 1 | 1 |
| Calculator hub | 1 | 1 |
| Individual calculators | 27 | 1 template |
| Country atlas hub | 1 | 1 |
| Country pages | 186 | 1 template |
| Section pages | 5 | 1 template |
| Article template | 0 | 1 template (built, no content yet) |
| Legal pages | 5 | 1 template |
| 404 / search / sitemap | 3 | 1 template |
| **Subtotal** | **764** | |

---

# 3. THE TOTAL

| | Pages |
|---|---:|
| Instrument pages | 187,807 |
| Supporting pages | 764 |
| **TOTAL** | **188,571** |

---

# 4. TEMPLATES TO DESIGN — the real work

Pages are generated. **Templates are designed.** There are only 16:

| # | Template | Used by | Priority |
|---|---|---:|---|
| 1 | Homepage | 1 | 1 |
| 2 | Market hub | 1 | 2 |
| 3 | Equity instrument | 60,111 | 3 |
| 4 | ETF instrument | 17,989 | 4 |
| 5 | Fund instrument | 40,000 | 5 |
| 6 | Bond instrument | 40,000 | 6 |
| 7 | Crypto instrument | 20,000 | 7 |
| 8 | Index instrument | 5,000 | 8 |
| 9 | FX instrument | 4,589 | 9 |
| 10 | Commodity instrument | 118 | 10 |
| 11 | Division page | 18 | 11 |
| 12 | Category / lane page | 516 | 12 |
| 13 | Calculator | 27 | 13 |
| 14 | Country atlas page | 186 | 14 |
| 15 | Section / article | 5 | 15 |
| 16 | Legal + 404 + search | 8 | 16 |

---

# 5. WHERE THEY LIVE — 11 Pages projects

20,000 files per project. Shard boundaries by **first letter of the instrument slug** — disjoint, no overlaps.

| Project | Covers | Pages |
|---|---|---:|
| `scalar-yield` (main) | homepage, market hub, 18 divisions, 104 categories, 412 lanes, 27 calculators + hub, 186 country pages + hub, 5 section pages, 5 legal, 404/search | **764** |
| `shard-01` … `shard-10` | instrument pages, ~18,781 each | **1,87,807** |
| **TOTAL** | **11 projects** | **1,88,571** |

⚠️ 1,87,807 ÷ 20,000 = 9.4 → **10 shards**, not 9. Each holds ~18,781 files, 1,219 under the limit.
⚠️ The main project carries only 764 supporting pages — 4% of its capacity.
⚠️ 11 projects of the 100 allowed. Free.

# 6. BUILD ORDER

| Phase | What | Pages | When |
|---|---:|---|
| 1 | Homepage + market hub | 2 | now |
| 2 | Equity template + 1 real page | 1 | now |
| 3 | Remaining 7 instrument templates | 7 | next |
| 4 | Division + category/lane pages | 534 | next |
| 5 | Calculators | 28 | next |
| 6 | Country atlas | 187 | next |
| 7 | Legal, 404, search | 8 | next |
| 8 | Data pipeline → generate all instruments | 1,87,807 | after templates approved |

---

# 7. WHAT WE DRAFT FIRST

Following your instruction — **homepage + one page per category**:

| Draft | Template |
|---|---|
| 1 | Homepage |
| 2 | Equity (Reliance or NVIDIA) |
| 3 | ETF |
| 4 | Fund |
| 5 | Government bond |
| 6 | Crypto |
| 7 | Index |
| 8 | FX pair |
| 9 | Commodity (gold) |
| 10 | Category / lane page |

10 drafts, then you review, then we generate.