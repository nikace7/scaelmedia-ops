"""Self-checks for the scripts. Run: python scripts/test_scripts.py  (no network, no extra installs)."""
import csv
import sys
from datetime import date
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent))

from audit_dns import grade_dmarc, grade_spf  # noqa: E402
from capacity_planner import new_prospects_per_day, per_inbox  # noqa: E402
from prep_leads import MxChecker, classify_email, norm_country, process  # noqa: E402

# --- prep_leads: email classification
assert classify_email("maya@brand.com") == ("A", "personal_work_email")
assert classify_email("info@brand.com")[0] == "B"
assert classify_email("hello.us@brand.com")[0] == "B"
assert classify_email("noreply@brand.com")[0] is None
assert classify_email("careers@brand.com")[0] is None
assert classify_email("x@mailinator.com") == (None, "disposable_domain")
assert classify_email("founder@gmail.com") == (None, "free_mailbox_not_work_email")
assert classify_email("not-an-email") == (None, "bad_syntax")
assert norm_country("United Kingdom") == "GB" and norm_country("uae") == "AE" and norm_country("Germany") is None

# --- prep_leads: full run on the sample file (fixed date so the test never drifts)
with (Path(__file__).parent / "sample_leads.csv").open(newline="", encoding="utf-8") as f:
    rows = list(csv.DictReader(f))
kept, rejected = process(rows, MxChecker(skip=True), date(2026, 12, 1), set())
by_email = {r["email"]: r for r in kept}
reasons = {r["email"]: r["reject_reason"] for r in rejected}

assert len(kept) == 5, kept
assert by_email["maya@northloom.example"]["tz_bucket"] == "americas"
assert by_email["maya@northloom.example"]["greeting"] == "Maya"
assert by_email["hello@harborhops.example"]["track"] == "B"
assert by_email["hello@harborhops.example"]["greeting"] == "Harbor & Hops Coffee team"
assert by_email["hello@harborhops.example"]["founder_ref"] == "Tom Fielding"
assert by_email["priya@kineticfuel.example"]["needs_review"] == "yes"  # AU + not from website
assert by_email["info@maplerootwellness.example"]["founder_ref"] == "your founder"
assert by_email["erik.lund@fjordactive.example"]["niche"] == "Apparel"
assert reasons == {
    "support@northloom.example": "same_brand_held_for_later",
    "leo@tinythreads.example": "below_revenue_floor",
    "aoife@oldmillsnacks.example": "inactive_store",
    "jonas@berlinbasics.example": "country_not_in_icp",
    "coastlineswim.founder@gmail.com": "free_mailbox_not_work_email",
}, reasons

# Founder beats general inbox even when the general inbox appears first
swapped = [rows[5], rows[0]]
kept2, rej2 = process(swapped, MxChecker(skip=True), date(2026, 12, 1), set())
assert [r["email"] for r in kept2] == ["maya@northloom.example"]
assert rej2[0]["email"] == "support@northloom.example"

# Do-not-contact: by exact email and by whole domain
_, rej_dnc = process(rows, MxChecker(skip=True), date(2026, 12, 1), set(),
                     frozenset({"maya@northloom.example", "kineticfuel.example"}))
dnc_hits = {r["email"] for r in rej_dnc if r["reject_reason"] == "do_not_contact"}
assert dnc_hits == {"maya@northloom.example", "priya@kineticfuel.example"}, dnc_hits

# Tier exclusion
kept3, _ = process(rows, MxChecker(skip=True), date(2026, 12, 1), {"T3"})
assert all(not r["compliance_tier"].startswith("T3") for r in kept3)

# --- audit_dns graders
assert grade_spf(["v=spf1 include:_spf.google.com ~all"])[0] == "PASS"
assert grade_spf(["v=spf1 include:a.com ~all", "v=spf1 include:b.com ~all"])[0] == "FAIL"
assert grade_spf(["v=spf1 +all"])[0] == "FAIL"
assert grade_spf([])[0] == "FAIL"
assert grade_dmarc(["v=DMARC1; p=quarantine; rua=mailto:x@y.com"])[0] == "PASS"
assert grade_dmarc(["v=DMARC1; p=none; rua=mailto:x@y.com"])[0] == "WARN"
assert grade_dmarc([])[0] == "FAIL"

# --- capacity planner
assert per_inbox(1, 20) == 0 and per_inbox(21, 20) == 0
assert per_inbox(22, 20) == 5 and per_inbox(36, 20) == 15 and per_inbox(60, 20) == 20
assert per_inbox(30, 8) == 8  # ramp never exceeds the chosen cap
assert new_prospects_per_day(80, 4) == 20

print("All checks passed.")
