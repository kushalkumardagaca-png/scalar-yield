# TUMBLR SETUP — SCALAR YIELD

5 November 2026

Tumblr allows **full HTML/CSS control**, which makes it the most useful social profile you'll own. Everywhere else you get a bio and a link.

---

# QUICK FACTS

| Item | Value |
|---|---|
| URL | `scalaryield.tumblr.com` |
| Title | Scalar Yield |
| Avatar | 1024 × 1024 px |
| Header | 1500 × 500 px |
| Bio | 160 characters |
| Theme | Custom HTML (not a Tumblr theme) |
| Cost | Free |

**Files you need** (all in `brand/final/`):

| File | Use |
|---|---|
| `icon-1024.png` | Avatar |
| `04-header-1500x500.png` | Header image |
| `03-og-1200x630.png` | Social share image |

---

# STEP 1 — CREATE THE BLOG

You already have a Tumblr account. You need a **secondary blog**, not a new account.

| | |
|---|---|
| **Direct link** | **https://www.tumblr.com/new/blog** |

1. Open the link above while logged in.
2. **Title:** `Scalar Yield`
3. **URL:** `scalaryield`
4. Leave **"Password protect this blog"** unticked.
5. Click **Create blog**.

> If the link 404s: click your **account icon** (top right) → **+ New** next to "Blogs".

**Note:** A secondary blog cannot follow, like, or send asks. It can post and it can be followed. That is all you need.

---

# STEP 2 — SET IDENTITY

Go to **https://www.tumblr.com/customize** — or click your avatar → the blog → **Edit appearance**.

## Avatar

Click the avatar circle → **Choose photo** → upload `brand/final/icon-1024.png` → **Save**.

## Header

**Edit appearance** → **Header image** → upload `brand/final/04-header-1500x500.png`.

⚠️ Tumblr crops the header differently on mobile. Use the **compact** version if the wordmark gets cut: `05-header-compact-800x200.png`.

## Title and description

| Field | Paste exactly |
|---|---|
| **Title** | `Scalar Yield` |
| **Description** | `Market data, calculators and country money guides. 1.87 lakh instruments across 15 economies, plus daily news and analysis. ANALYSE · CAPITALISE · MAXIMISE` |

That description is exactly **155 characters** — same as every other profile.

---

# STEP 3 — THEME COLOURS

**Edit appearance** → scroll to colours. Set these six and nothing else:

| Setting | Hex |
|---|---|
| Background | `#F8F0E3` |
| Text | `#241610` |
| Link | `#BC5B33` |
| Link hover | `#9C4522` |
| Title / accent | `#BC5B33` |
| Border / muted | `#E8D5B8` |

Leave the theme itself as-is for now — Step 5 replaces it entirely.

---

# STEP 4 — CUSTOM PAGES

**Edit appearance** → **Edit theme** → scroll to **Add a page**. Create these five:

| Page title | URL | Content |
|---|---|---|
| About | `/about` | Same About text as the website |
| Data & Sources | `/data-sources` | List the free sources used |
| Disclaimer | `/disclaimer` | Not investment advice |
| Privacy | `/privacy` | No tracking, no data sale |
| Contact | `/contact` | `scalaryield.official@gmail.com` |

For each: **Add a page** → title → URL → paste text → tick **"Show a link to this page"** → **Save**.

⚠️ Skip **Custom Layout** for now. Use the standard layout; the theme in Step 5 will style them.

---

# STEP 5 — CUSTOM THEME

Two routes. **Start with Route A.**

## Route A — built-in theme, restyled (30 seconds)

**Edit theme** → **Browse themes** → pick **"Optica"** or **"Indigo"** (both are clean, text-first, work well for finance) → **Save**.

Then **Advanced options** → **Add custom CSS** → paste:

```css
:root{--cream:#F8F0E3;--ink:#241610;--terra:#BC5B33;--deep:#9C4522;--tan:#E8D5B8}
body{background:var(--cream);color:var(--ink);
  font-family:Inter,-apple-system,"Segoe UI",sans-serif;
  font-size:16px;line-height:1.7}
h1,h2,h3,.title{font-family:"Playfair Display",Georgia,serif;
  font-weight:700;letter-spacing:-.01em;color:var(--ink)}
a{color:var(--terra);text-decoration:none}
a:hover{color:var(--deep);text-decoration:underline}
hr,.border{border-color:var(--tan)}
blockquote{border-left:3px solid var(--terra);color:#7A6A58}
</style>
```

**Note:** Tumblr's CSS box doesn't need the opening `<style>` — start directly with `:root{`.

## Route B — full custom HTML (later, optional)

**Edit theme** → **Edit HTML** → select all → replace with your own theme.

Tumblr's templating uses `{block:Posts}` … `{/block:Posts}`. This is a bigger job and **not needed to launch**. Route A gets you 90% there.

⚠️ **Javascript:** Tumblr blocks JS in themes until you request access. If a theme needs it, use the support form → category "Customizing your Tumblr" → ask them to enable Javascript for `scalaryield.tumblr.com`.

---

# STEP 6 — POSTING RULES

Tumblr rewards **visual, short, link-out** posts. Not article dumps.

| Rule | Detail |
|---|---|
| **Format** | Photo or Quote post, 1 image + 1–3 sentences |
| **Length** | Under 300 characters |
| **Link** | Always link back in the caption, never in a "click here" |
| **Frequency** | 2–3 posts/day maximum |
| **Tags** | 8–12 tags, mixing broad and specific |
| **Never** | Repost the full article — Tumblr penalises duplicate walls of text |

## Standard tag set

```
finance, investing, stockmarket, markets, money,
personalfinance, globalfinance, marketdata,
scalaryield, [topic tag], [country tag]
```

## Post types that work

| Type | Example |
|---|---|
| **Chart-of-the-day** | Gold vs dollar, one image, one line of commentary |
| **Number-of-the-day** | "60,111 listed companies. 15 economies. One screen." |
| **Quote card** | A one-line insight over the cream background |
| **Link post** | New calculator or country page |

---

# STEP 7 — VERIFY

| Check | Where |
|---|---|
| Blog loads | `https://scalaryield.tumblr.com` |
| Avatar shows | Top-left of the blog |
| Header shows | Top of the blog |
| Bio correct | Under the title |
| 5 pages live | `/about`, `/data-sources`, `/disclaimer`, `/privacy`, `/contact` |
| Colours right | Cream background, terracotta links |
| First post published | Anything — the account looks dead empty |

---

# WHAT TO RECORD BACK

Once done, the canonical values change:

| Value | New |
|---|---|
| Tumblr | `https://scalaryield.tumblr.com` |

That URL gets added to the website footer and to `docs/BUILD-CONTEXT.md`. Ten platforms will then be complete.

---

# IF SOMETHING FAILS

| Problem | Fix |
|---|---|
| `tumblr.com/new/blog` 404s | Use avatar → **+ New** → blog |
| URL taken | Try `scalaryieldofficial` or `scalar-yield` |
| Can't find "Edit theme" | Go direct: `https://www.tumblr.com/customize/scalaryield` |
| Custom CSS box missing | **Edit theme** → **Advanced options** → bottom |
| Header looks wrong on phone | Swap to `05-header-compact-800x200.png` |
