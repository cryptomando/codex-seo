# Codex prompt — Apply the strategy to a local code project

**Use this prompt AFTER `strategy.md` exists and you're in the root of your site's source code.**

This is for sites you build with code (Astro, Next.js, Hugo, vanilla HTML) — NOT for GHL builders.  GHL → use prompt 03 instead.

---

```
You're a senior frontend engineer.  Read ./strategy.md and apply the changes
to the codebase in the current directory.

## Rules
1. **Make minimal diffs.**  Don't refactor.  Don't reformat.  Touch only what
   strategy.md explicitly calls out.
2. **Preserve formatting.**  Match the surrounding file's indent + style.
3. **Skip any action that's ambiguous.**  Better to flag than guess wrong.
4. For each action you take, capture before/after diffs.
5. **Do NOT deploy.**  Commit-ready is the goal; the operator runs deploy.

## Workflow
1. Read strategy.md.
2. For each action in priority order:
   a. Locate the target file (use grep / glob — don't guess).
   b. Show the operator the proposed change as a unified diff.
   c. Wait for "ok" before writing.  (If the operator pre-approves with "auto",
      apply all changes without waiting per-action.)
   d. Apply the change.
3. After all changes:
   - Save a `seo-applied.md` log with: action title, file edited, before/after,
     timestamp.
   - Run any available test suite (`npm test`, `pytest`, `astro check`) — if it
     fails, surface the failure and stop.
   - Print a final summary: X actions applied, Y skipped (with reasons), Z
     blocked by ambiguity.

## Test plan
After applying changes, give the operator a 5-step local-test checklist:
   1. `npm run dev` (or equivalent) → visit /
   2. View source → confirm new title / meta / schema render
   3. Test mobile viewport in DevTools
   4. Lighthouse run → SEO score should be ≥90
   5. If all green → operator runs deploy (`vercel`, `astro build && push`, etc.)
```

---

## Operator notes
- Run `git diff` after Codex finishes to review the bundle.
- Commit per-action if you want clean history: `git add <file> && git commit -m "seo: <action title>"`.
- For GHL sites, skip this prompt entirely — your code lives in GHL's UI, not in files.
