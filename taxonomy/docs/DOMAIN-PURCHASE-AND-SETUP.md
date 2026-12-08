# BUY A DOMAIN ON CLOUDFLARE AND USE IT

5 November 2026 · Scalar Yield

Buying at Cloudflare is the right call: they sell at **registry cost with no markup**, WHOIS privacy is free, and the domain is auto-added as a DNS zone — so there is no nameserver change to wait on.

---

# PART 1 — BUY THE DOMAIN

## What you need first

| Item | Why |
|---|---|
| Cloudflare account | You already have one |
| Card or PayPal on the account | Cloudflare charges at checkout |
| An email you check | ICANN requires contact verification |

## Step 1 — Open the registration page

**Direct link: https://dash.cloudflare.com/?to=/:account/domains/register**

Or: log in → left sidebar → **Domain Registration** → **Register Domains**.

## Step 2 — Search the name

Type `scalaryield` (no extension). Cloudflare returns every available TLD with its price.

If `scalaryield.com` shows **Available** at roughly $10–11/year, take it.

⚠️ If it shows a very high price, it's a **registry-premium** domain — Cloudflare **cannot sell those**. Stop and pick a different name.

## Step 3 — Checkout

1. Select `scalaryield.com` → **Purchase**.
2. Pick duration — **1 year** is fine; auto-renew is on by default.
3. Confirm contact details. These become the WHOIS record, but WHOIS privacy masks them publicly at no cost.
4. Pay.

The zone is created **automatically** and the domain is added to your account. No nameservers to change.

## Step 4 — Verify the email

ICANN sends a verification email within minutes. **Click the link.** If you don't within 15 days, the domain is suspended — this catches people out constantly.

## Step 5 — Confirm it's active

Dashboard → your domain should show **Active** with a green tick.

That's it. You own it.

---

# PART 2 — CONNECT IT TO YOUR SITE

Your site is a Cloudflare Pages project. Attaching a domain takes about two minutes.

## Step 6 — Add the apex domain to Pages

1. **Direct link: https://dash.cloudflare.com/?to=/:account/workers-and-pages**
2. Click your project — `scalar-yield`.
3. Tab: **Custom domains**.
4. **Set up a custom domain**.
5. Enter `scalaryield.com` → **Continue**.
6. Cloudflare creates the DNS record itself because the zone is on your account → **Activate domain**.

Certificate issues in about a minute.

## Step 7 — Add www

Repeat step 6 with `www.scalaryield.com`.

Then pick one as canonical. **Use the apex** — `scalaryield.com`.

## Step 8 — Redirect www → apex

Dashboard → your domain → **Rules** → **Redirect Rules** → **Create rule**:

| Field | Value |
|---|---|
| Rule name | `www to apex` |
| When incoming requests match | Custom filter expression |
| Expression | `http.host eq "www.scalaryield.com"` |
| Then | **Dynamic redirect** |
| Expression | `concat("https://scalaryield.com", http.request.uri.path)` |
| Status code | **301** |
| Preserve query string | ✅ tick |

**Deploy.**

## Step 9 — Test

Open `https://scalaryield.com` — your site loads.

Open `https://www.scalaryield.com` — it bounces to the apex.

Both should show the padlock. If they do, you're live.

---

# PART 3 — THE 15 SHARDS

Your 2,82,816 URLs don't fit in one Pages project (20,000 file limit). You'll run 15 projects. Each needs its own hostname.

| Project | Hostname |
|---|---|
| Main | `scalaryield.com` |
| Shard 1 | `s1.scalaryield.com` |
| Shard 2 | `s2.scalaryield.com` |
| … | … |
| Shard 14 | `s14.scalaryield.com` |

For each shard: open the project → **Custom domains** → **Set up a custom domain** → enter `s1.scalaryield.com` → Activate.

**Wildcard SSL is included free** on Cloudflare, so all 14 subdomains get certificates at no cost.

## Link them together

Every shard page links back to `scalaryield.com` for navigation. Readers never see the shard hostname — they arrive from search, read, and click into the main site.

⚠️ **Never add a URL-prefix property in Search Console per shard.** One Domain property covers all of it (see `docs/DOMAIN-STRATEGY.md`).

---

# PART 4 — AFTER THE DOMAIN IS LIVE

| Task | Where |
|---|---|
| **Search Console** — add a **Domain property** | `https://search.google.com/search-console` → Add property → **Domain** → `scalaryield.com` → verify by DNS TXT (auto-adds on Cloudflare) |
| **Bing Webmaster** | Import from Search Console |
| **Google Analytics 4** | One property for the whole domain |
| **AdSense** | One site: `scalaryield.com` |
| **Sitemap** | Submit `https://scalaryield.com/sitemap-index.xml` |
| **Canonical tags** | Update from `scalar-yield.pages.dev` to `scalaryield.com` |
| **Social profiles** | Update the website link on all ten |

---

# COST

| Item | Cost |
|---|---|
| `.com` registration | **~$10–11/year** at registry cost |
| Renewal | Same — no price hike |
| WHOIS privacy | **Free** |
| DNS | **Free** |
| SSL — apex, www, 14 shards | **Free** |
| Pages hosting | **Free** |
| **Total** | **~₹900/year** |

No upsells, no first-year discount that jumps at renewal.

---

# KNOWN LIMITS

| Limit | Detail |
|---|---|
| **No premium domains** | Registry-premium names can't be bought at Cloudflare |
| **~200 TLDs** | Fewer than Namecheap; `.com` is supported |
| **Email only support** | No phone or live chat |
| **60-day transfer lock** | Can't move the domain for 60 days after registering |
| **Apex needs Cloudflare DNS** | Fine here — the zone is already on Cloudflare |

---

# THE ORDER THAT MATTERS

**Buy after the site is built**, not before — that's your own rule. Until then everything stays on `scalar-yield.pages.dev`.

When you're ready:

1. Buy the domain (Part 1, 5 minutes)
2. Verify the email (1 click)
3. Attach to the main project (Step 6)
4. Add www + redirect (Steps 7–8)
5. Attach the 14 shards (Part 3)
6. Search Console Domain property
7. Update canonicals sitewide

**Steps 1–4 take under 30 minutes. The rest is a day's work spread over a week of DNS and certificate settling.**

---

# TROUBLESHOOTING

| Problem | Cause | Fix |
|---|---|---|
| "Domain not available" | Taken | Try another name |
| Price is 10× expected | Registry-premium | Cloudflare can't sell it — choose differently |
| Domain suspended after 2 weeks | ICANN email not clicked | Click the verification link |
| Custom domain stuck "Pending" | DNS not propagated | Wait 15 min, reload |
| Certificate error on subdomain | Wildcard not yet issued | Wait 5 min, then reload |
| `www` doesn't redirect | Redirect rule not deployed | Re-check Step 8, ensure **Deploy** was clicked |
| Site loads on pages.dev but not domain | Custom domain not activated | Re-check Step 6, hit **Activate domain** |
