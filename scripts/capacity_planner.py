"""Daily send capacity, warmup ramp, and prospect throughput for a given inbox setup.

Usage:
    python scripts/capacity_planner.py --domains 2 --inboxes-per-domain 2
    python scripts/capacity_planner.py --domains 3 --inboxes-per-domain 3 --cap 25 --steps 4

The ramp below is the same one in docs/WARMUP_28_DAY_PLAYBOOK.md. Change it in both places or neither.
Weekdays only: cold email goes out Mon–Fri in each prospect's local business hours.
"""
from __future__ import annotations

import argparse
import sys

HARD_MAX_PER_INBOX = 25
MAX_INBOXES_PER_DOMAIN = 3
WEEKDAYS_PER_MONTH = 21.7

# (first_day, last_day, cold emails per inbox per day, label). Days are calendar days from Day 1 of warmup.
RAMP = [
    (1, 21, 0, "Warmup only - Quickly in Test Mode, peer warmup running"),
    (22, 28, 5, "Soft launch (after pre-launch gate)"),
    (29, 35, 10, "Ramp"),
    (36, 42, 15, "Ramp"),
    (43, None, None, "Steady state (your --cap)"),
]


def per_inbox(day: int, cap: int) -> int:
    for first, last, n, _ in RAMP:
        if day >= first and (last is None or day <= last):
            return cap if n is None else min(n, cap)
    return cap


def new_prospects_per_day(daily_emails: float, steps: int) -> float:
    """At steady state every prospect consumes up to `steps` emails, so new starts ~ capacity / steps."""
    return daily_emails / steps


def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--domains", type=int, default=2)
    ap.add_argument("--inboxes-per-domain", type=int, default=2)
    ap.add_argument("--cap", type=int, default=20, help="steady-state emails/inbox/day INCLUDING follow-ups")
    ap.add_argument("--steps", type=int, default=4, help="emails per sequence")
    ap.add_argument("--reply-rate", type=float, default=0.03, help="assumption: replies per prospect")
    ap.add_argument("--positive-share", type=float, default=0.35, help="assumption: share of replies that are positive")
    args = ap.parse_args(argv)

    if args.cap > HARD_MAX_PER_INBOX:
        print(f"Refusing: --cap {args.cap} is above the {HARD_MAX_PER_INBOX}/inbox/day guardrail.")
        return 1
    if args.inboxes_per_domain > MAX_INBOXES_PER_DOMAIN:
        print(f"Refusing: more than {MAX_INBOXES_PER_DOMAIN} inboxes per domain concentrates risk. Buy another domain.")
        return 1
    inboxes = args.domains * args.inboxes_per_domain

    print(f"Setup: {args.domains} domains x {args.inboxes_per_domain} inboxes = {inboxes} inboxes, "
          f"steady cap {args.cap}/inbox/day, {args.steps}-step sequence\n")
    print(f"{'Days':<10}{'/inbox':>7}{'total/day':>11}{'new leads/day':>15}  Phase")
    for first, last, _, label in RAMP:
        n = per_inbox(first, args.cap)
        total = n * inboxes
        days = f"{first}-{last}" if last else f"{first}+"
        print(f"{days:<10}{n:>7}{total:>11}{new_prospects_per_day(total, args.steps):>15.1f}  {label}")

    steady = args.cap * inboxes
    new_month = new_prospects_per_day(steady, args.steps) * WEEKDAYS_PER_MONTH
    replies = new_month * args.reply_rate
    positive = replies * args.positive_share
    print(f"\nSteady state per month (~{WEEKDAYS_PER_MONTH} weekdays):")
    print(f"  emails sent ............ {steady * WEEKDAYS_PER_MONTH:,.0f}")
    print(f"  new prospects started .. {new_month:,.0f}")
    print(f"  replies @ {args.reply_rate:.0%} ......... {replies:,.1f}")
    print(f"  positive @ {args.positive_share:.0%} of replies {positive:,.1f}")
    print(f"\nLeads to have ready per month: ~{new_month:,.0f} (+20% buffer for rejects = {new_month * 1.2:,.0f})")
    print("Reply/positive rates are assumptions - replace with your real numbers after 4 weeks.")
    return 0


if __name__ == "__main__":
    sys.exit(main())
