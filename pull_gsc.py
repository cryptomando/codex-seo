"""Pull Google Search Console data for one property and dump JSON to stdout.

Usage:
    python pull_gsc.py --site "sc-domain:yoursite.com"  --days 90  > gsc_data.json
    python pull_gsc.py --site "https://yoursite.com/"   --days 28  > gsc_data.json

The output is consumed by the Codex prompts in ./prompts/ — keep the schema
stable (queries / pages / dates / devices / countries arrays) so the LLM
doesn't have to be re-prompted every time we tweak the puller.

Credentials: drops a service-account JSON path in GSC_SERVICE_ACCOUNT_JSON
(env var) OR loads ./gsc-service-account.json from the current directory.

Requires:  pip install google-api-python-client google-auth
"""
from __future__ import annotations

import argparse
import json
import os
import sys
from datetime import date, timedelta
from pathlib import Path

SCOPES = [
    "https://www.googleapis.com/auth/webmasters.readonly",
    "https://www.googleapis.com/auth/webmasters",
]


def _service():
    try:
        from google.oauth2 import service_account  # type: ignore
        from googleapiclient.discovery import build  # type: ignore
    except ImportError:
        sys.exit("Install: pip install google-api-python-client google-auth")

    sa_path = os.environ.get("GSC_SERVICE_ACCOUNT_JSON") or "gsc-service-account.json"
    if not Path(sa_path).exists():
        sys.exit(
            f"Service-account JSON not found at: {sa_path}\n"
            "Either drop the file at ./gsc-service-account.json or set the\n"
            "GSC_SERVICE_ACCOUNT_JSON env var to its path."
        )
    creds = service_account.Credentials.from_service_account_file(sa_path, scopes=SCOPES)
    return build("searchconsole", "v1", credentials=creds, cache_discovery=False)


def _query(svc, site_url: str, *, start: str, end: str, dimensions: list[str],
           filters: list[dict] | None = None, row_limit: int = 1000) -> list[dict]:
    body = {
        "startDate":  start,
        "endDate":    end,
        "dimensions": dimensions,
        "rowLimit":   row_limit,
    }
    if filters:
        body["dimensionFilterGroups"] = [{"filters": filters}]
    resp = svc.searchanalytics().query(siteUrl=site_url, body=body).execute()
    return resp.get("rows", [])


def pull(site_url: str, days: int = 90) -> dict:
    svc = _service()
    end   = date.today() - timedelta(days=2)   # GSC has a 1-2 day lag
    start = end - timedelta(days=days)
    s, e  = start.isoformat(), end.isoformat()

    # 1. Top queries — what people are searching for that finds you
    queries = _query(svc, site_url, start=s, end=e, dimensions=["query"], row_limit=200)
    # 2. Top pages — which pages get traffic
    pages   = _query(svc, site_url, start=s, end=e, dimensions=["page"],  row_limit=200)
    # 3. Country breakdown (helps decide if you're targeting right geo)
    geo     = _query(svc, site_url, start=s, end=e, dimensions=["country"], row_limit=50)
    # 4. Device split (mobile vs desktop)
    device  = _query(svc, site_url, start=s, end=e, dimensions=["device"], row_limit=10)
    # 5. Daily series — useful for trend detection
    daily   = _query(svc, site_url, start=s, end=e, dimensions=["date"], row_limit=400)
    # 6. Query+page join — which page ranks for which query (limited rows)
    q_p     = _query(svc, site_url, start=s, end=e, dimensions=["query", "page"], row_limit=400)

    # Property metadata
    try:
        site_info = svc.sites().get(siteUrl=site_url).execute()
    except Exception:
        site_info = {"siteUrl": site_url}

    # Sitemaps registered
    sitemaps_meta: list[dict] = []
    try:
        smaps = svc.sitemaps().list(siteUrl=site_url).execute().get("sitemap", []) or []
        for sm in smaps:
            sitemaps_meta.append({
                "path":         sm.get("path"),
                "last_submitted": sm.get("lastSubmitted"),
                "last_downloaded": sm.get("lastDownloaded"),
                "is_pending":   sm.get("isPending"),
                "errors":       sm.get("errors"),
                "warnings":     sm.get("warnings"),
            })
    except Exception:
        pass

    return {
        "_about":     "GSC pull — feed this directly into ./prompts/01-strategy.md",
        "site_url":   site_url,
        "site_info":  site_info,
        "window":     {"start": s, "end": e, "days": days},
        "totals":     _totals(queries, pages),
        "top_queries": queries,
        "top_pages":   pages,
        "by_country":  geo,
        "by_device":   device,
        "daily":       daily,
        "query_x_page": q_p,
        "sitemaps":    sitemaps_meta,
    }


def _totals(queries: list[dict], pages: list[dict]) -> dict:
    def sum_metric(rows, k): return round(sum(r.get(k, 0) for r in rows), 2)
    return {
        "n_unique_queries": len(queries),
        "n_unique_pages":   len(pages),
        "total_clicks":     int(sum_metric(queries, "clicks")),
        "total_impressions": int(sum_metric(queries, "impressions")),
        "avg_position":     round(sum(r.get("position", 0) for r in queries) / max(len(queries), 1), 2),
    }


def _cli() -> int:
    ap = argparse.ArgumentParser(prog="pull_gsc", description=__doc__)
    ap.add_argument("--site", required=True,
                    help="sc-domain:example.com  OR  https://example.com/  (must match GSC property type)")
    ap.add_argument("--days", type=int, default=90, help="Lookback window in days (default 90)")
    ap.add_argument("--out", default="-", help="Output file path (default: stdout)")
    args = ap.parse_args()

    data = pull(args.site, args.days)
    payload = json.dumps(data, indent=2, ensure_ascii=False, default=str)
    if args.out == "-":
        print(payload)
    else:
        Path(args.out).write_text(payload, encoding="utf-8")
        print(f"wrote {args.out}  ({len(payload):,} bytes)", file=sys.stderr)
    return 0


if __name__ == "__main__":
    sys.exit(_cli())
