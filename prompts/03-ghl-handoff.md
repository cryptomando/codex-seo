# Codex prompt — Turn the strategy into a GoHighLevel (GHL) operator playbook

**Use this when your site is built in GHL's Sites/Funnels builder** (not in code).
This prompt produces a click-by-click guide your friend can follow inside GHL's UI.

---

```
You're producing a step-by-step operator playbook for someone updating a
GoHighLevel (GHL) site based on ./strategy.md.

The operator can't run code or call APIs — they will be clicking around the
GHL Sites builder by hand.  Your output must be DIRECT INSTRUCTIONS they can
follow without thinking.

## Output format
Save the result as `ghl-playbook.md`.  Use this structure:

    # GHL update playbook — {site name}
    Generated {today}.   Source: strategy.md

    ## Pre-flight (do once before starting)
    1. Open GHL → Sites → select your site → Pages
    2. Make a duplicate of the page you're about to edit (Pages → ⋯ → Duplicate).
       Name it "{original-name} — backup pre-SEO".
    3. Open DevTools (F12) → Network tab → mobile view (375px wide).
       Keep this open the whole session.

    ## Updates (in priority order)

    ### 1. [Action title from strategy.md]   ·   ~10 min
    **Why:** [one sentence from the strategy]

    **Where to click:**
       1. Sites → Pages → "{page name}"
       2. In the editor, scroll to the "{section identifier}" section
       3. Click the H1 / paragraph / button you're updating

    **What to paste:**
    ```
    [the exact new copy / title / meta / etc — paste-ready, no markdown]
    ```

    **GHL-specific gotchas:**
       - If updating page metadata: Settings (top-right gear) → SEO → Page Title +
         Description.
       - If adding schema.org JSON-LD: Settings → SEO → Header Tracking Code →
         paste inside `<script type="application/ld+json"> … </script>`.
       - If editing the H1: click section → click headline → text panel on right
         → replace.  Don't change the "section type" or you'll lose the styling.

    **Verify:**
       1. Click Preview (top-right).  Open in incognito.
       2. Right-click → View page source → ctrl-F for the new text.  Should appear.
       3. On mobile (DevTools 375px), the text should still fit + readable.

    ---

    ### 2. ...

## Rules for the playbook
1. **Every step assumes zero context.**  Don't say "go to the SEO settings" — say
   "click the gear icon top-right, click SEO".
2. **Every copy block is paste-ready.**  Operator should never have to compose
   text.  If strategy.md was vague, expand it now.
3. **Group changes by page.**  If 3 actions are on /pricing/, batch them so the
   operator doesn't open + close the page 3 times.
4. **Skip actions GHL can't do.**  E.g. .htaccess rules, custom server-side
   redirects.  Note them at the bottom under "Out-of-scope for GHL".

## Final section of the playbook
Always end with:

    ## After all updates
    1. In GHL → Sites → Publish (or "Push to live" depending on the plan tier).
    2. Wait 5 minutes for CDN cache.
    3. Open the live URL in incognito.  Re-verify changes appear.
    4. In Google Search Console:
       a. URL Inspection → paste the updated page URL → Request Indexing.
       b. Repeat for each changed page.
    5. Re-run `python pull_gsc.py … > gsc_after.json` after 14 days and diff
       against the original gsc_data.json to measure impact.

After writing ghl-playbook.md, print a summary line: "✓ wrote ghl-playbook.md
— {N} actions across {M} pages, estimated total time {H}h{M}m".
```
