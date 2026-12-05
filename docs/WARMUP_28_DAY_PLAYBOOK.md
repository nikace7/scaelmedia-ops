# 28-Day Warmup Playbook ($0 path)

New domains and mailboxes have no reputation. Warmup builds it with low, steady, *two-way* email before any cold email goes out. The ramp here matches `scripts/capacity_planner.py` — change both together.

**Honest expectations:** warmup helps, but it's not magic. What really protects you afterwards is small volume, clean lists, plain-text relevant emails, and real replies.

---

## Current setup (started 2026-12-05)

All 9 Microsoft 365 inboxes warm in **Instantly warmup pools**. Instantly is used for warmup only: no campaigns, no leads, no agents there. Quickly is the only cold sender.

| Instantly workspace | Inboxes | Ends |
|---|---|---|
| Partner's paid workspace | nischal@ on all 3 domains, niks@scaelmediahq.com | Ask partner |
| Free trial #1 | niks@getscaelmedia.com, niks@tryscaelmedia.com | ~2026-12-19 |
| Free trial #2 | nikesh@getscaelmedia.com, nikesh@scaelmediahq.com | ~2026-12-19 |
| Free trial #3 | nikesh@tryscaelmedia.com | ~2026-12-19 |

Each trial allows 2 mailboxes, lasts 14 days, then the workspace is deleted. Warmup defaults are +1/day, a 10/day cap and a 30% reply rate.

- **By 2026-12-18:** decide how days 15–21 get covered. Options: Instantly Growth ($47/mo) for one workspace, or manual peer warmup (below) for the 5 trial inboxes.
- **2026-12-26 (Day 21):** run [ops/prelaunch-gate.md](../ops/prelaunch-gate.md). Test Mode stays ON until every box is ticked.
- **Reconnecting a mailbox:** Instantly's Microsoft app already has tenant consent. Let Microsoft's "Stay signed in?" page finish before closing the tab, or the connect silently fails.

---

## Your three $0 warmup sources

| Source | What it is | Use for |
|---|---|---|
| **Manual peer warmup** | You email between your outreach inboxes **and** 3–5 friendly outside addresses (your personal Gmail/Outlook/Yahoo, a friend or two who'll reply) | Every inbox, every day. Most "human" signal |
| **darkzwarmer** (`darkzOGx/darkzwarmer`, MIT, self-hosted) | Automates cross-domain warmup mail between *your own* inboxes on a 28-day ramp with delayed auto-replies; uses SMTP/IMAP | Automating the inbox-to-inbox part. Read its README, run it in its own folder. With Google Workspace it needs an **App Password** per mailbox (turn on 2-Step Verification for the user first; admin must allow app passwords). Never give it your main account password |
| **TrulyInbox free tier** (optional) | External warmup network | One "anchor" inbox only. Check their current free-tier terms before signing up |

Limitation to know: warming only between your own 4–9 inboxes is a weak signal (same Google account, same owner). That's why the outside addresses and real replies matter.

---

## Before Day 1 (setup checklist)
- [ ] `audit_dns.py` → MX, SPF, DKIM PASS on every outreach domain; DMARC present
- [ ] 301 redirect works
- [ ] Each mailbox: real first/last name, profile photo, plain signature: `Name · Title · Scaelmedia` (no links, no images, no logo)
- [ ] Each mailbox: log in once in a browser, open a few Google welcome emails, star one
- [ ] Quickly installed, inboxes connected, **Test Mode ON**
- [ ] Seed accounts ready: your personal Gmail, Outlook.com, Yahoo

---

## Day-by-day (per inbox)

"Warmup sends" = emails to your other inboxes / seed / friendly addresses. "Cold sends" = real prospects through Quickly.

| Days | Warmup sends/day | Cold sends/day | What you do |
|---|---|---|---|
| **1–3** | 2 | 0 | Write short, real-sounding emails (meeting times, a question, a link-free note). Reply to every one you receive. |
| **4–7** | 4 | 0 | Add 1 reply thread per day that goes 3+ messages back and forth. In seed inboxes, if anything landed in Spam: open it → **Not spam** → move to Inbox → star it. |
| **8–10** | 6 | 0 | Start darkzwarmer (or keep manual). Add one outside friendly address to the rotation. |
| **11–14** | 8 | 0 | First mail-tester.com check per inbox (target 9/10+). DMARC reports should show only Google as a sender. |
| **15–17** | 10 | 0 | Build campaigns in Quickly in **Test Mode** (Operator Guide §5). Run the Test Mode drill. |
| **18–21** | 12 | 0 | Seed test: send a realistic *copy* of step 1 to your seed accounts — must land in Inbox on all three. **Day 21: run [ops/prelaunch-gate.md](../ops/prelaunch-gate.md).** DMARC → `p=quarantine` if reports are clean. |
| **22–24** | 12 | **5** | Gate passed → Test Mode OFF. Only Track A, best-fit leads first. Read every bounce. |
| **25–28** | 12 | **5** | Hold at 5. Check daily KPIs below. Day 28: review — green → follow the ramp. |
| 29–35 | 10 | 10 | |
| 36–42 | 10 | 15 | |
| 43+ | 8–10 (keep forever) | 20 (max 25 only after 2 green weeks) | Warmup never fully stops. |

Cold sends include follow-ups: a mailbox set to 20/day sends 20 total, whatever step they are.

---

## Health KPIs (check daily from Day 22)

| KPI | Green | Yellow — hold volume flat | **Red — pause that inbox today** |
|---|---|---|---|
| Hard bounce rate (per inbox, 7-day) | < 1% | 1–3% | **> 3%** |
| Spam complaints (Google Postmaster) | 0 | — | **any ≥ 0.1%, or a complaint reply** |
| Seed test placement (3 providers) | 3/3 Inbox | 2/3 | **≤ 1/3** |
| Reply rate (7-day) | > 2% | 1–2% | **< 0.5% after 150+ sends** (= likely spam folder) |
| mail-tester score | ≥ 9 | 8 | **< 8** |
| Blacklists (MXToolbox) | none | — | **any listing of the domain** |
| Quickly inbox health | OK | — | **token errors / sending errors** |

Google Postmaster Tools (https://postmaster.google.com — add each outreach domain, verify with a TXT record in Cloudflare) only shows data at higher Gmail volumes; empty dashboards early on are normal.

## Red-flag playbook (what to do when something goes red)
1. Pause that inbox's cold sends in Quickly (set daily limit to 0). Keep warmup running.
2. Find the cause: one bad list? (bounces) a spammy word/link? (placement) too much volume? (sudden drop)
3. Fix it, then 5 clean warmup-only days, then restart cold at 5/day and re-ramp.
4. Two reds in the same domain within 30 days → retire that domain from cold, keep it warming, and add a fresh domain (start this playbook from Day 1).

---

## When to pay for warmup (after Client #1)
Upgrade to a paid warmup network or more domains when **any** is true:
- You run 6+ outreach inboxes and manual peer warmup takes > 20 min/day.
- Seed placement stays at 2/3 or worse for a week despite fixes.
- You want > 300 cold emails/day total (that's 15+ inboxes — see [ops/scale-and-cloud-upgrade.md](../ops/scale-and-cloud-upgrade.md)).
