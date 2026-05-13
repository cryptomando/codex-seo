# Codex prompt — Produce an SEO strategy from GSC data

**Use this prompt with Codex (OpenAI CLI) after running `python pull_gsc.py … > gsc_data.json`.**

Paste the prompt below into Codex.  It expects `gsc_data.json` to exist in the current directory.

---

```
You're an SEO strategist.  Read ./gsc_data.json (last 90 days of Google Search Console
data for this property) and produce a prioritized optimization plan.

## Step 1 — Diagnose
Summarize the current state in ≤6 bullets:
  • Total clicks / impressions / avg CTR / avg position
  • Top 5 queries we already rank for (rank ≤10) — what's driving traffic
  • Top 5 STRIVING queries (rank 11-30, impressions >50) — biggest near-term opportunities
  • Top 5 pages by clicks
  • Mobile vs desktop split — does our site favor one but Google sends the other?
  • Country breakdown — are we ranking outside our target geography?

## Step 2 — Strategy
Produce 5-10 concrete actions ranked by ROI (impact ÷ effort).  Each action is:
  - **Action** (one line title)
  - **Why** (1-2 sentences w/ specific numbers from the data, e.g. "query 'X' has 423
    impressions at position 14 → moving to top-10 = ~+85 clicks/mo")
  - **Where** (which page / file / section of the site)
  - **What to change** (literal copy / schema / meta — paste-ready)
  - **Effort**: 5 / 30 / 60 / 240 minutes

Examples of good actions:
  - Rewrite a page title to include a high-impression query the page is striving for
  - Add a missing H1 / meta description / schema.org block
  - Build a FAQ block answering long-tail queries the site is already getting impressions for
  - Internal-link from a high-traffic page to a striving page
  - Submit / re-submit sitemap (check sitemaps array in the data)

## Step 3 — Write the strategy to disk
Save the result as `strategy.md` in the current directory.  Use this structure:

    # SEO strategy — {site_url}   ({window.start} → {window.end})

    ## Snapshot
    [step 1 bullets]

    ## Prioritized actions
    ### 1. [action title]   ·   effort: 30 min
    **Why:** …
    **Where:** /path/to/page.html (or section name in GHL builder)
    **What to change:**
    ```
    [literal new title / meta / heading / schema JSON-LD]
    ```

    ### 2. ...

After writing strategy.md, print a short "✓ wrote strategy.md — X actions" message
and stop.  Don't apply any changes yet — that's the next prompt's job.
```

---

## Tips for the operator

- If `top_queries` is mostly branded terms (your own biz name), you have low organic discovery → focus the strategy on **content gaps** (FAQ, blog topics, service pages).
- If `avg_position` is high (>15) on most queries, you need **basics** before content — schema markup, meta descriptions, internal linking.
- If `sitemaps` array is empty or has errors, **fix that first** — Google can't crawl what it doesn't know about.
