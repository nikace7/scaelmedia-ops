# CLAUDE.md — Scaelmedia Ops Operating Manual

You (Claude Code) are working inside **Scaelmedia's** outreach + client-delivery repo.
Scaelmedia is a Klaviyo email & SMS retention agency for Shopify DTC brands.
The owner is a beginner with Docker, DNS, and cloud consoles.

## How to talk to the owner
- Any manual click in Cloudflare, Google Cloud, Google Admin, Microsoft, or Docker Desktop = numbered steps,
  exact menu names, what they should see when it worked, and what to do if it didn't. No jargon without a one-line meaning.
- Shell commands are PowerShell (Windows 11). One command per code block.
- Before anything irreversible (DNS change on `scaelmedia.com`, deleting Docker volumes, turning off Test Mode) — ask first.

## Hard guardrails (never break, even if asked casually — push back and explain)
1. **`scaelmedia.com` never sends cold email.** Not as From, Reply-To, link, signature URL, or tunnel hostname for sending. It's for the website and client mail only.
2. **No Port 25 / self-hosted MTA.** No Mailcow, Postal, Stalwart, Postfix, or "send directly" code. Mail leaves only through Google Workspace / Microsoft 365 APIs (OAuth) or an authenticated provider SMTP relay on 587/465.
3. **Klaviyo is for opted-in client lists only.** Never import cold leads into Klaviyo, never use a client's Klaviyo for Scaelmedia prospecting.
4. **No Zoho Mail free plan** for automated sending (IMAP/POP is disabled on new free accounts).
5. **No open-tracking pixels, no click tracking** on cold campaigns. Step 1 has zero links.
6. **No live SMTP probing** (RCPT TO checks, "email verifier" scripts that connect to port 25) from this PC. Lead cleaning = syntax + DNS/MX + disposable/role tagging + dedupe only.
7. **Caps:** ≤ 25 emails/day per inbox *including follow-ups*, 2–3 inboxes per outreach domain, ramp starts at 5/day after warmup.
8. **Copy:** plain text, < 125 words, 0 images, 0 attachments, opt-out line in every email.
9. **Secrets:** nothing real goes in git. `.env`, lead CSVs, OAuth JSON, tunnel tokens, `backups/` are git-ignored — keep it that way.
10. **Quickly Test Mode stays ON** until every box in `ops/prelaunch-gate.md` is ticked.

## Map of the repo
| Path | What |
|---|---|
| `docker-compose.yml` | Quickly + Postgres; profiles `tunnel` (cloudflared), `ai` (Ollama), `analytics` (Metabase) |
| `scripts/metabase_roles.sql` | Creates Metabase's DB and the `analytics_ro` allowlisted read-only login |
| `scripts/prep_leads.py` | Raw lead CSV -> Quickly-ready CSVs split by Track (A founder / B general inbox) × time-zone bucket |
| `scripts/audit_dns.py` | MX/SPF/DKIM/DMARC + 301 redirect checker |
| `scripts/capacity_planner.py` | Ramp schedule + prospect throughput from inbox count |
| `scripts/test_scripts.py` | Self-checks for the scripts — run after any script change |
| `docs/` | Setup guides (DNS, tunnel/OAuth, warmup, compliance, daily operator routine) |
| `outreach/` | ICP + niche angles (public) |
| `private/` | **Git-ignored, own private repo.** Offer + pricing, email sequences, reply scripts |
| `klaviyo-delivery/` | Client delivery (opted-in Klaviyo work) — fully separate from outreach |
| `ops/` | Go/No-Go launch gate, post-Client-#1 upgrade roadmap, `metabase/` dashboard queries |

## Working rules
- After editing anything in `scripts/`: `python scripts/test_scripts.py` must pass.
- Python: stdlib + `dnspython` only. Don't add pandas/requests unless a real need appears.
- Lead data lives in `leads/` (git-ignored): `leads/raw/` in, `leads/ready/` out.
- Quickly config (daily limits, schedules, tracking toggles, AI provider) lives in its web UI — document changes in `docs/OPERATOR_GUIDE.md` rather than guessing at its API.
- Quickly does **not** document spintax. Copy alternates go in as **variants** ("Add Variant"), never raw `{a|b}` text.
- Compliance content is practical guidance, not legal advice; say so when asked.

## Git history
- **One logical change = one commit.** Don't bundle a script fix with a docs rewrite. Commit as soon as a change is complete and verified (tests pass for script changes).
- Conventional commits: `type(scope): summary` in lowercase imperative, ≤ 72 chars. Types: `feat`, `fix`, `refactor`, `docs`, `test`, `chore`, `ci`. Scopes: `infra`, `scripts`, `outreach`, `delivery`, `ops`.
- Body (optional) explains *why*, not what the diff already shows.
- Never commit `.env`, lead CSVs, `backups/`, or anything from `leads/`. Run `git status` before every commit.
- Work on `main` only for docs/typo fixes; anything bigger goes on a branch (`feat/...`, `fix/...`) and merges via PR.
