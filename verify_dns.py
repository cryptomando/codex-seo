"""DNS TXT-record propagation checker for Google Search Console domain
verification. Run this AFTER you add the TXT record to your registrar but
BEFORE you click "Verify" in the GSC UI — saves you a round-trip if DNS
hasn't propagated yet.

Usage:
    python verify_dns.py yourdomain.com
    python verify_dns.py yourdomain.com --expect-token "google-site-verification=ABC123..."

Walks the public DNS resolvers Google checks against (8.8.8.8, 1.1.1.1,
your local resolver) and reports which see the record.
"""
from __future__ import annotations

import argparse
import socket
import subprocess
import sys


RESOLVERS = ["8.8.8.8", "1.1.1.1", ""]   # "" = system default


def _dig_txt(domain: str, resolver: str) -> list[str]:
    """Try `dig` first (Linux/macOS/WSL). Fall back to nslookup (Windows)."""
    try:
        cmd = ["dig", "+short", "TXT", domain]
        if resolver:
            cmd.insert(1, f"@{resolver}")
        out = subprocess.check_output(cmd, stderr=subprocess.DEVNULL, timeout=8, text=True)
        return [line.strip().strip('"') for line in out.splitlines() if line.strip()]
    except (subprocess.CalledProcessError, FileNotFoundError, subprocess.TimeoutExpired):
        pass

    # Windows fallback
    try:
        cmd = ["nslookup", "-type=TXT", domain]
        if resolver:
            cmd.append(resolver)
        out = subprocess.check_output(cmd, stderr=subprocess.DEVNULL, timeout=8, text=True)
        records = []
        for line in out.splitlines():
            line = line.strip()
            if "=" in line and "text =" in line.lower():
                rec = line.split("=", 1)[1].strip().strip('"')
                records.append(rec)
            elif line.startswith('"') and line.endswith('"'):
                records.append(line.strip('"'))
        return records
    except Exception:
        return []


def _cli() -> int:
    ap = argparse.ArgumentParser(prog="verify_dns")
    ap.add_argument("domain", help="domain to query (e.g. example.com)")
    ap.add_argument("--expect-token", default="",
                    help="If set, exit 0 only when this exact TXT record is seen on all resolvers.")
    args = ap.parse_args()

    print(f"Checking TXT records on {args.domain} across {len(RESOLVERS)} resolvers…\n")
    all_seen: list[str] = []
    by_resolver: dict[str, list[str]] = {}
    for r in RESOLVERS:
        label = r or "system default"
        recs = _dig_txt(args.domain, r)
        by_resolver[label] = recs
        all_seen.extend(recs)
        print(f"=== {label} ===")
        if not recs:
            print("  (no TXT records returned)")
        for rec in recs:
            print(f"  • {rec[:120]}")
        print()

    if args.expect_token:
        wanted = args.expect_token.strip().strip('"')
        ok_resolvers = sum(1 for label, recs in by_resolver.items() if any(wanted in rec for rec in recs))
        if ok_resolvers == len(by_resolver):
            print(f"✓ '{wanted[:60]}…' visible on ALL {len(by_resolver)} resolvers — safe to click Verify in GSC.")
            return 0
        else:
            print(f"⚠ Token visible on {ok_resolvers}/{len(by_resolver)} resolvers. DNS still propagating. Try again in 5-10 min.")
            return 2

    return 0


if __name__ == "__main__":
    sys.exit(_cli())
