# MANY PROJECTS → ONE DOMAIN, AT ZERO COST

5 November 2026 · Scalar Yield

---

# THE PROBLEM, PRECISELY

| Limit | Value |
| --- | --- |
| Cloudflare Pages files per project | **20,000** |
| Cloudflare Pages projects per account | **100** |
| Your pages needed | **1,87,807** |
| Therefore projects needed | **10** |
| Apex domain required for Workers routes | **yes, if you want path routing** |

You need 10 hosts but one address. Every option below gets you there; they differ in cost, speed to set up, and how the URL looks.

---

# THE FOUR OPTIONS

## OPTION 1 — Free subdomain with real DNS control ⭐ best free path

There are two services that give you a **second-level name you control the nameservers of**, free, indefinitely:

| Service | You get | Approval | NS delegation | Verdict |
| --- | --- | --- | --- | --- |
| **dpdns.org** (DigitalPlat) | `scalaryield.dpdns.org` | **Minutes** | ✅ Yes, to any provider | **Use this now** |
| **EU.org** | `scalaryield.eu.org` | **Weeks to months** | ✅ Yes | Apply today, use later |

**Why NS delegation matters:** it lets you point the name at Cloudflare, which makes it a real Cloudflare zone. Only then can you use Workers route patterns — the mechanism that puts 10 projects on one hostname by path.

### The stack

```
scalaryield.dpdns.org          ← free, you control DNS
        │  NS → Cloudflare
        ▼
Cloudflare zone
        │  route patterns
        ├── /*/a*    → Worker 1  (20,000 files)
        ├── /*/b*    → Worker 2
        ├── …
        └── /*/j*    → Worker 10
```

10 Workers, one hostname, **static asset requests free and unlimited**. Workers are only *invoked* when no file matches, so normal traffic costs nothing.

⚠️ **Two things to test before relying on this:**
1. Cloudflare must accept `scalaryield.dpdns.org` as a zone. Subdomain zones are supported but sometimes need the parent to permit delegation. **Test it in 10 minutes** — do not build the site around this until it resolves.
2. `scalaryield.dpdns.org` looks unprofessional in bios. It is a bridge, not a destination.

## OPTION 2 — Keep `.pages.dev`, shard by subdomain

```
scalar-yield.pages.dev          ← core site (already live)
markets.scalar-yield.pages.dev  ← shard 1
funds.scalar-yield.pages.dev    ← shard 2
```

- **Cost:** ₹0, works today, no new services
- **Ugly:** yes. `.pages.dev` in the URL of a finance site reads as a hobby project
- **SEO:** the core `.pages.dev` would outrank its own shards; authority splits

Verdict: acceptable for staging, not for launch.

## OPTION 3 — Buy the domain (~₹900/yr)

`scalaryield.com` at Cloudflare Registrar, at cost.

- Apex zone, full control, Workers routes work immediately
- Looks like a real publication
- One-time-per-year decision you will make eventually anyway

Verdict: **the correct end state.** Every free option above is a bridge to this.

## OPTION 4 — Don't shard at all

Stay on one Pages project and cap at 20,000 pages.

- 20,000 instrument pages + 516 category pages + core pages
- Free, simple, one URL, no routing tricks
- Covers the top 20,000 instruments — which is ~90% of search demand

**The long tail (1.67 lakh pages) is not where traffic comes from.** The top 20,000 companies and funds carry almost all searches. Sharding to 1.87 lakh earns very little extra and costs a lot of complexity.

---

# MY RECOMMENDATION

**Build now on one Pages project. Cap at 20,000 pages. Do not shard yet.**

Reasoning:

| | One project | 10 projects |
| --- | --- | --- |
| Complexity | None | Zone, routes, 10 deploys, 10 build configs |
| Cost | ₹0 | ₹0, but fragile |
| SEO | All authority on one host | Split across shards until unified |
| Rebuild time | 2 min | 20 min |
| Covers | Top 20,000 instruments | All 1.87 lakh |
| Marginal traffic from the extra 1.67 lakh | — | **Small** |

**Sequence:**

1. **Today** — build on `scalar-yield.pages.dev`, one project, top 20,000 pages. Nothing blocked.
2. **In parallel, free** — register `scalaryield.dpdns.org` and test whether Cloudflare accepts it as a zone. Costs nothing, answers the question definitively.
3. **Apply to EU.org today** — approval takes weeks; start the clock now so it's ready when you need it.
4. **When revenue justifies it** — buy `scalaryield.com` (~₹900). Move to it. Everything else becomes a redirect.

---

# WHAT NOT TO DO

| Tempting | Why it fails |
| --- | --- |
| A Worker reverse-proxying all 10 shards | Every request invokes the Worker → 100,000/day cap → 429s |
| Client-side redirect between shards | Broken UX, no SEO, breaks everything |
| 10 separate `.pages.dev` subdomains as the final answer | Authority splits, looks unprofessional |
| Waiting for `scalaryield.com` before building | Nothing about the build needs the domain |

---

# THE 10-MINUTE TEST

Before any of this matters, verify option 1 is real:

1. Go to **https://dash.dpdns.org** (DigitalPlat)
2. Register `scalaryield.dpdns.org`
3. Choose **external nameservers** → enter Cloudflare's pair
4. In Cloudflare: **Add a site** → `scalaryield.dpdns.org` → Free
5. If Cloudflare accepts it as a zone and shows it **Active** → option 1 works
6. If it refuses ("not a registrable domain") → option 1 is dead, and the only real answer is buying the domain

**Do this test before we build anything around sharding.** Report back what Cloudflare says.
