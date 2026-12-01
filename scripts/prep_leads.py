"""Clean a raw lead CSV and split it into Quickly-ready CSVs.

Safe checks only: syntax, DNS MX lookup, disposable/role/free-mail tagging, ICP filters, dedupe.
It NEVER connects to a mail server (no port-25 probing from your home IP).

Usage:
    python scripts/prep_leads.py leads/raw/my_list.csv
    python scripts/prep_leads.py scripts/sample_leads.csv --skip-mx      # offline test
    python scripts/prep_leads.py my.csv --exclude-tier T3                # drop strict-consent markets

Input columns (header names, case-insensitive):
    company, website, niche, country, est_monthly_revenue_usd, last_product_added (YYYY-MM-DD),
    klaviyo_detected (yes/no), first_name, last_name, title, email, email_source (optional: website/linkedin/...)

Output (leads/ready/ by default):
    track-a_americas.csv, track-a_emea.csv, track-a_apac.csv,
    track-b_americas.csv, track-b_emea.csv, track-b_apac.csv, rejected.csv
Each output row has an `email` column (required by Quickly); every other column becomes a {{variable}}.
"""
from __future__ import annotations

import argparse
import csv
import re
import sys
from datetime import date, datetime, timedelta
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent

MIN_REVENUE_USD = 50_000
ACTIVE_WITHIN_DAYS = 274  # ~9 months

EMAIL_RE = re.compile(r"^[a-z0-9.!#$%&'*+/=?^_`{|}~-]+@([a-z0-9-]+\.)+[a-z]{2,}$")

# Shared inboxes that are fine to contact politely (Track B).
ROUTABLE_ROLES = {
    "info", "hello", "hi", "hey", "contact", "team", "support", "help", "care", "customercare",
    "customerservice", "service", "sales", "shop", "store", "office", "enquiries", "inquiries",
}
# Never email these.
BLOCKED_ROLES = {
    "noreply", "no-reply", "donotreply", "do-not-reply", "abuse", "postmaster", "hostmaster",
    "webmaster", "privacy", "legal", "dpo", "gdpr", "compliance", "security", "careers", "jobs",
    "hr", "recruiting", "billing", "accounts", "accounting", "invoices", "returns", "orders",
    "press", "media", "unsubscribe", "mailer-daemon", "spam",
}
FREE_MAIL = {
    "gmail.com", "googlemail.com", "yahoo.com", "hotmail.com", "outlook.com", "live.com", "msn.com",
    "icloud.com", "me.com", "aol.com", "proton.me", "protonmail.com", "gmx.com", "yandex.com",
}
# ponytail: small hand list; swap for a maintained disposable-domain list if junk slips through.
DISPOSABLE = {
    "mailinator.com", "guerrillamail.com", "10minutemail.com", "tempmail.com", "temp-mail.org",
    "yopmail.com", "trashmail.com", "getnada.com", "sharklasers.com", "dispostable.com",
    "maildrop.cc", "throwawaymail.com", "fakeinbox.com", "mintemail.com", "emailondeck.com",
}

# country alias -> (ISO code, time-zone bucket, compliance tier)
_COUNTRIES = {
    "US": ("americas", "T1"), "CA": ("americas", "T3"),
    "GB": ("emea", "T2"), "NL": ("emea", "T2"), "SE": ("emea", "T2"), "DK": ("emea", "T3"),
    "NO": ("emea", "T2"), "CH": ("emea", "T3"), "IE": ("emea", "T2"), "AE": ("emea", "T2"),
    "AU": ("apac", "T3"), "NZ": ("apac", "T3"), "SG": ("apac", "T3"),
}
_ALIASES = {
    "USA": "US", "UNITED STATES": "US", "UNITED STATES OF AMERICA": "US", "CANADA": "CA",
    "UK": "GB", "UNITED KINGDOM": "GB", "GREAT BRITAIN": "GB", "ENGLAND": "GB", "SCOTLAND": "GB",
    "WALES": "GB", "NORTHERN IRELAND": "GB", "NETHERLANDS": "NL", "THE NETHERLANDS": "NL",
    "HOLLAND": "NL", "SWEDEN": "SE", "DENMARK": "DK", "NORWAY": "NO", "SWITZERLAND": "CH",
    "IRELAND": "IE", "UAE": "AE", "UNITED ARAB EMIRATES": "AE", "AUSTRALIA": "AU",
    "NEW ZEALAND": "NZ", "SINGAPORE": "SG",
}
TIER_LABEL = {
    "T1": "T1_US_CAN-SPAM_opt-out",
    "T2": "T2_B2B_legit-interest_opt-out",
    "T3": "T3_strict_consent-or-published",
}

NICHES = {
    "apparel": "Apparel", "fashion": "Apparel", "clothing": "Apparel", "streetwear": "Apparel",
    "activewear": "Apparel", "food & beverage": "Food & Beverage", "food and beverage": "Food & Beverage",
    "food": "Food & Beverage", "beverage": "Food & Beverage", "coffee": "Food & Beverage",
    "snacks": "Food & Beverage", "supplements": "Supplements", "supplement": "Supplements",
    "nutrition": "Supplements", "health": "Health & Fitness", "wellness": "Health & Fitness",
    "fitness": "Health & Fitness", "health & fitness": "Health & Fitness",
    "health/wellness/fitness": "Health & Fitness", "health & wellness": "Health & Fitness",
}
# Short phrase dropped into copy as {{niche_hook}} (see outreach/icp-and-angles.md).
NICHE_HOOK = {
    "Apparel": "size/back-in-stock and new-drop flows",
    "Food & Beverage": "reorder timing and subscription flows",
    "Supplements": "replenishment flows timed to when a bottle runs out",
    "Health & Fitness": "post-purchase education and replenishment flows",
}


def norm_country(raw: str) -> str | None:
    c = raw.strip().upper()
    c = _ALIASES.get(c, c)
    return c if c in _COUNTRIES else None


def norm_niche(raw: str) -> str | None:
    return NICHES.get(raw.strip().lower())


def bare_domain(url_or_domain: str) -> str:
    d = re.sub(r"^https?://", "", url_or_domain.strip().lower()).split("/")[0]
    return d.removeprefix("www.")


def classify_email(email: str) -> tuple[str | None, str]:
    """Return (track, reason). track is 'A', 'B', or None (rejected)."""
    if not EMAIL_RE.match(email):
        return None, "bad_syntax"
    local, domain = email.split("@")
    if domain in DISPOSABLE:
        return None, "disposable_domain"
    if domain in FREE_MAIL:
        return None, "free_mailbox_not_work_email"
    base = re.split(r"[.+_-]", local)[0]
    if local in BLOCKED_ROLES or base in BLOCKED_ROLES:
        return None, "blocked_role_account"
    if local in ROUTABLE_ROLES or base in ROUTABLE_ROLES:
        return "B", "general_inbox"
    return "A", "personal_work_email"


def is_yes(v: str) -> bool:
    return v.strip().lower() in {"yes", "y", "true", "1"}


def check_icp(row: dict, today: date) -> str | None:
    """Return a reject reason, or None if the row fits the ICP."""
    if not is_yes(row.get("klaviyo_detected", "")):
        return "klaviyo_not_detected"
    if not norm_niche(row.get("niche", "")):
        return "niche_not_in_icp"
    if not norm_country(row.get("country", "")):
        return "country_not_in_icp"
    rev = re.sub(r"[^\d.]", "", row.get("est_monthly_revenue_usd", ""))
    if rev and float(rev) < MIN_REVENUE_USD:
        return "below_revenue_floor"
    added = row.get("last_product_added", "").strip()
    if added:
        try:
            if datetime.strptime(added, "%Y-%m-%d").date() < today - timedelta(days=ACTIVE_WITHIN_DAYS):
                return "inactive_store"
        except ValueError:
            return "bad_last_product_added_date"
    return None


class MxChecker:
    def __init__(self, skip: bool):
        self.skip = skip
        self.cache: dict[str, str | None] = {}

    def __call__(self, domain: str) -> str | None:
        """Return a reject reason or None if the domain accepts mail."""
        if self.skip:
            return None
        if domain not in self.cache:
            self.cache[domain] = self._lookup(domain)
        return self.cache[domain]

    @staticmethod
    def _lookup(domain: str) -> str | None:
        import dns.exception
        import dns.resolver

        try:
            answers = dns.resolver.resolve(domain, "MX", lifetime=8)
        except (dns.resolver.NXDOMAIN, dns.resolver.NoAnswer, dns.resolver.NoNameservers):
            return "no_mx_record"
        except dns.exception.DNSException:
            return "dns_error_retry_later"
        if all(str(r.exchange) in (".", "") for r in answers):
            return "null_mx_domain_refuses_mail"
        return None


def build_row(row: dict, track: str) -> dict:
    country = norm_country(row["country"])
    bucket, tier = _COUNTRIES[country]
    niche = norm_niche(row["niche"])
    first = row.get("first_name", "").strip().title()
    last = row.get("last_name", "").strip().title()
    company = row.get("company", "").strip()
    source = row.get("email_source", "").strip().lower()
    if track == "A":
        greeting = first or "there"
        founder_ref = first
    else:
        greeting = f"{company} team" if company else "there"
        founder_ref = f"{first} {last}".strip() or "your founder"
    return {
        "email": row["email"],
        "first_name": first,
        "last_name": last,
        "company": company,
        "website": bare_domain(row.get("website", "")),
        "title": row.get("title", "").strip(),
        "niche": niche,
        "niche_hook": NICHE_HOOK[niche],
        "country": country,
        "greeting": greeting,
        "founder_ref": founder_ref,
        "track": track,
        "tz_bucket": bucket,
        "compliance_tier": TIER_LABEL[tier],
        # T3 markets: only conspicuously published addresses (e.g. on their own site) without manual review.
        "needs_review": "yes" if tier == "T3" and source != "website" else "no",
    }


def load_dnc(path: Path) -> frozenset[str]:
    """Do-not-contact list: one email or domain per line (a CSV with an 'email' header also works)."""
    if not path.exists():
        return frozenset()
    entries = (line.split(",")[0].strip().lower() for line in path.read_text(encoding="utf-8-sig").splitlines())
    return frozenset(e for e in entries if e and e != "email")


def process(rows: list[dict], mx: MxChecker, today: date, exclude_tiers: set[str],
            dnc: frozenset[str] = frozenset()):
    kept: list[dict] = []
    rejected: list[dict] = []
    seen_emails: set[str] = set()
    company_owner: dict[str, int] = {}  # company domain -> index in kept

    for raw in rows:
        row = {k.strip().lower(): (v or "").strip() for k, v in raw.items() if k}
        row["email"] = row.get("email", "").lower()
        reason = None
        track, why = classify_email(row["email"])
        if track is None:
            reason = why
        elif row["email"] in dnc or row["email"].split("@")[1] in dnc:
            reason = "do_not_contact"
        elif row["email"] in seen_emails:
            reason = "duplicate_email"
        else:
            reason = check_icp(row, today)
        if not reason:
            tier = _COUNTRIES[norm_country(row["country"])][1]
            if tier in exclude_tiers:
                reason = f"excluded_tier_{tier}"
        if not reason:
            reason = mx(row["email"].split("@")[1])
        if reason:
            rejected.append({**row, "reject_reason": reason})
            continue

        seen_emails.add(row["email"])
        out = build_row(row, track)
        # One live contact per brand per run; prefer the founder (Track A) over the general inbox.
        key = out["website"] or row["email"].split("@")[1]
        if key in company_owner:
            idx = company_owner[key]
            if kept[idx]["track"] == "B" and track == "A":
                rejected.append({**kept[idx], "reject_reason": "same_brand_held_for_later"})
                kept[idx] = out
            else:
                rejected.append({**row, "reject_reason": "same_brand_held_for_later"})
            continue
        company_owner[key] = len(kept)
        kept.append(out)
    return kept, rejected


def write_csv(path: Path, rows: list[dict]) -> None:
    if not rows:
        return
    fields = list(dict.fromkeys(k for r in rows for k in r))
    with path.open("w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=fields, restval="")
        w.writeheader()
        w.writerows(rows)


def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("input", type=Path)
    ap.add_argument("--out", type=Path, default=ROOT / "leads" / "ready")
    ap.add_argument("--skip-mx", action="store_true", help="skip DNS lookups (offline testing)")
    ap.add_argument("--exclude-tier", action="append", default=[], choices=["T1", "T2", "T3"])
    ap.add_argument("--dnc", type=Path, default=ROOT / "leads" / "do-not-contact.csv",
                    help="do-not-contact list (emails or domains, one per line)")
    args = ap.parse_args(argv)

    with args.input.open(newline="", encoding="utf-8-sig") as f:
        rows = list(csv.DictReader(f))
    dnc = load_dnc(args.dnc)
    print(f"Do-not-contact entries loaded: {len(dnc)} ({args.dnc})")
    kept, rejected = process(rows, MxChecker(args.skip_mx), date.today(), set(args.exclude_tier), dnc)

    args.out.mkdir(parents=True, exist_ok=True)
    for old in args.out.glob("track-*.csv"):
        old.unlink()  # stale files from a previous run would get re-imported by mistake
    print(f"Input rows: {len(rows)}  ->  ready: {len(kept)}  rejected: {len(rejected)}")
    for track in ("a", "b"):
        for bucket in ("americas", "emea", "apac"):
            part = [r for r in kept if r["track"].lower() == track and r["tz_bucket"] == bucket]
            write_csv(args.out / f"track-{track}_{bucket}.csv", part)
            if part:
                review = sum(r["needs_review"] == "yes" for r in part)
                print(f"  track-{track}_{bucket}.csv  {len(part):>4} leads  ({review} need compliance review)")
    write_csv(args.out / "rejected.csv", rejected)
    if rejected:
        counts: dict[str, int] = {}
        for r in rejected:
            counts[r["reject_reason"]] = counts.get(r["reject_reason"], 0) + 1
        print("  rejected.csv by reason: " + ", ".join(f"{k}={v}" for k, v in sorted(counts.items())))
    print(f"Output folder: {args.out}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
