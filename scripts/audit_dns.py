"""Audit email DNS for the brand domain and every outreach domain.

Checks: MX, SPF, DKIM, DMARC on all domains; on outreach domains also that the website
301-redirects to the brand domain. Read-only DNS + one HTTP request per domain. No mail is sent.

Usage:
    python scripts/audit_dns.py                                  # reads BRAND_DOMAIN / OUTREACH_DOMAINS from .env
    python scripts/audit_dns.py outreach-one.com outreach-two.com
    python scripts/audit_dns.py --selectors google               # DKIM selectors to probe

Exit code 1 if anything FAILs (handy before the pre-launch gate).
"""
from __future__ import annotations

import argparse
import http.client
import os
import sys
from pathlib import Path
from urllib.parse import urlsplit

ROOT = Path(__file__).resolve().parent.parent
PASS, WARN, FAIL = "PASS", "WARN", "FAIL"


def load_env(path: Path = ROOT / ".env") -> dict[str, str]:
    """Tiny .env reader (KEY=value lines). Real env vars win."""
    env: dict[str, str] = {}
    if path.exists():
        for line in path.read_text(encoding="utf-8").splitlines():
            line = line.strip()
            if line and not line.startswith("#") and "=" in line:
                k, v = line.split("=", 1)
                env[k.strip()] = v.strip().strip('"').strip("'")
    env.update({k: v for k, v in os.environ.items() if k in {"BRAND_DOMAIN", "OUTREACH_DOMAINS", "DKIM_SELECTORS"}})
    return env


def txt(name: str) -> list[str]:
    import dns.exception
    import dns.resolver

    try:
        return [b"".join(r.strings).decode(errors="replace") for r in dns.resolver.resolve(name, "TXT", lifetime=8)]
    except dns.exception.DNSException:
        return []


def check_mx(domain: str) -> tuple[str, str]:
    import dns.exception
    import dns.resolver

    try:
        hosts = sorted(str(r.exchange).rstrip(".").lower() for r in dns.resolver.resolve(domain, "MX", lifetime=8))
    except dns.exception.DNSException:
        return FAIL, "no MX record - this domain cannot receive replies"
    provider = "Google" if any("google" in h for h in hosts) else "Microsoft" if any("outlook" in h for h in hosts) else "other"
    return PASS, f"{provider}: {', '.join(hosts)}"


def grade_spf(records: list[str]) -> tuple[str, str]:
    spf = [r for r in records if r.lower().startswith("v=spf1")]
    if not spf:
        return FAIL, "no SPF record"
    if len(spf) > 1:
        return FAIL, f"{len(spf)} SPF records - must be exactly ONE (merge them)"
    rec = spf[0]
    terms = [t.lstrip("+-~?").lower() for t in rec.split()[1:]]
    # ponytail: counts top-level lookups only; nested includes can push past 10 - use mxtoolbox SPF check if close.
    lookups = sum(
        t in ("a", "mx", "ptr") or t.startswith(("include:", "a:", "a/", "mx:", "mx/", "exists:", "redirect=", "ptr:"))
        for t in terms
    )
    if "+all" in rec.split() or "all" in rec.split():
        return FAIL, f"'+all' lets anyone send as you: {rec}"
    if lookups > 10:
        return FAIL, f"{lookups} top-level DNS lookups (limit 10): {rec}"
    if not ("-all" in rec or "~all" in rec):
        return WARN, f"should end with ~all or -all: {rec}"
    return PASS, rec


def check_dkim(domain: str, selectors: list[str]) -> tuple[str, str]:
    found = [s for s in selectors if any("p=" in r for r in txt(f"{s}._domainkey.{domain}"))]
    if found:
        return PASS, "selector(s): " + ", ".join(found)
    return FAIL, f"no DKIM key at {', '.join(s + '._domainkey' for s in selectors)} (did you click 'Start authentication'?)"


def grade_dmarc(records: list[str]) -> tuple[str, str]:
    dm = [r for r in records if r.lower().startswith("v=dmarc1")]
    if not dm:
        return FAIL, "no DMARC record at _dmarc"
    tags = dict(
        (p.split("=", 1)[0].strip().lower(), p.split("=", 1)[1].strip())
        for p in dm[0].split(";") if "=" in p
    )
    policy = tags.get("p", "").lower()
    if policy not in {"none", "quarantine", "reject"}:
        return FAIL, f"invalid policy: {dm[0]}"
    if "rua" not in tags:
        return WARN, f"no rua= (you get no reports): {dm[0]}"
    if policy == "none":
        return WARN, f"p=none is fine for the first 2 weeks, then move to quarantine: {dm[0]}"
    return PASS, dm[0]


def check_redirect(domain: str, brand: str) -> tuple[str, str]:
    results = []
    for scheme, conn_cls in (("http", http.client.HTTPConnection), ("https", http.client.HTTPSConnection)):
        try:
            conn = conn_cls(domain, timeout=10)
            conn.request("GET", "/", headers={"User-Agent": "scaelmedia-dns-audit"})
            resp = conn.getresponse()
            loc = resp.getheader("Location", "")
            conn.close()
        except OSError as e:
            return FAIL, f"{scheme}://{domain} unreachable ({e.__class__.__name__}) - is the @ record proxied (orange cloud)?"
        host = (urlsplit(loc).hostname or "").removeprefix("www.")
        if resp.status in (301, 308) and host == brand:
            results.append(f"{scheme} {resp.status}")
            continue
        if resp.status in (302, 307) and host == brand:
            return WARN, f"{scheme}://{domain} -> {loc} is {resp.status}; make it a permanent 301"
        return FAIL, f"{scheme}://{domain} returned {resp.status} {loc or ''}".strip()
    return PASS, f"-> {brand} ({', '.join(results)})"


def audit(domain: str, brand: str, selectors: list[str], is_outreach: bool) -> list[tuple[str, str, str]]:
    rows = [
        ("MX", *check_mx(domain)),
        ("SPF", *grade_spf(txt(domain))),
        ("DKIM", *check_dkim(domain, selectors)),
        ("DMARC", *grade_dmarc(txt(f"_dmarc.{domain}"))),
    ]
    if is_outreach:
        rows.append(("301", *check_redirect(domain, brand)))
    return rows


def main(argv: list[str] | None = None) -> int:
    env = load_env()
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("domains", nargs="*", help="outreach domains (default: OUTREACH_DOMAINS in .env)")
    ap.add_argument("--brand", default=env.get("BRAND_DOMAIN", "scaelmedia.com"))
    ap.add_argument("--selectors", default=env.get("DKIM_SELECTORS", "google,selector1,selector2"))
    args = ap.parse_args(argv)

    brand = args.brand.lower()
    outreach = [d.strip().lower() for d in (args.domains or env.get("OUTREACH_DOMAINS", "").split(",")) if d.strip()]
    outreach = [d for d in outreach if not d.startswith("outreach-domain-")]  # skip .env.example placeholders
    selectors = [s.strip() for s in args.selectors.split(",") if s.strip()]
    if brand in outreach:
        print(f"FAIL: {brand} is listed as an outreach domain. The brand domain must NEVER send cold email.")
        return 1

    any_fail = False
    for domain, is_outreach in [(brand, False)] + [(d, True) for d in outreach]:
        print(f"\n== {domain}  ({'outreach' if is_outreach else 'BRAND - no cold email'})")
        for check, status, detail in audit(domain, brand, selectors, is_outreach):
            any_fail |= status == FAIL
            print(f"  [{status}] {check:<5} {detail}")
    if not outreach:
        print("\n(No outreach domains yet - add them to OUTREACH_DOMAINS in .env or pass them as arguments.)")
    print("\nAlso check manually once a week: https://mxtoolbox.com/blacklists.aspx and Google Postmaster Tools.")
    return 1 if any_fail else 0


if __name__ == "__main__":
    sys.exit(main())
