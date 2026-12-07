# Pre-Launch Gate — Go / No-Go

Quickly **Test Mode stays ON** until every box is ticked. One unticked box = **No-Go**. Run this on warmup Day 21 (see [docs/WARMUP_28_DAY_PLAYBOOK.md](../docs/WARMUP_28_DAY_PLAYBOOK.md)).

Date checked: ________  Checked by: ________

## 1. Business decisions
- [ ] Contract rule chosen and written in `private/outreach/offer-and-pricing.md`
- [ ] Real postal address chosen for signatures (virtual mailbox/registered address is fine)
- [ ] Teardown process rehearsed once on a brand you're *not* emailing (Loom recorded, ≤ 3 min)
- [ ] Calendar booking method ready (times offered in replies, or a booking page for later steps)

## 2. Domains & DNS
- [ ] `.venv\Scripts\python scripts/audit_dns.py` → every outreach domain: MX, SPF, DKIM, 301 = **PASS**; DMARC present with `rua`
- [ ] `scaelmedia.com` NOT in `OUTREACH_DOMAINS`, NOT in any Quickly inbox, NOT in any signature or copy
- [ ] `scaelmedia.com` resolves, loads a real website, and has its own SPF/DKIM/DMARC for client mail (it returned NXDOMAIN when this repo was built)
- [ ] No outreach domain on any blacklist (MXToolbox)
- [ ] Google Postmaster Tools: all outreach domains verified

## 3. Mailboxes & warmup
- [ ] 2–3 mailboxes per outreach domain, each with real name, photo, plain signature (no links/images)
- [ ] 21 days of warmup completed with no red KPIs in the last 7 days
- [ ] mail-tester.com ≥ 9/10 for **every** mailbox
- [ ] Seed test of the actual step-1 copy → Inbox at Gmail, Outlook.com, Yahoo (3/3) from every mailbox

## 4. Infrastructure
- [ ] `docker compose ps` → app, db, cloudflared (and ollama) running/healthy
- [ ] Quickly reachable only via `https://ops.<domain>` behind Cloudflare Access (private window shows the Access login)
- [ ] Port 8000 bound to 127.0.0.1 (no router port forwarding anywhere)
- [ ] `BASE_URL` in `.env` is the tunnel address (`https://ops.<domain>`), and a test email's `List-Unsubscribe` header (Gmail → ⋮ → **Show original**) points there, not to `localhost`, and opening that link in a private window shows Quickly's unsubscribe page, not a Cloudflare login (bypass app, tunnel guide Part B step 6)
- [ ] `.env` has no blank required values; `.env` and `leads/` are not in any git commit (`git status` clean of them)
- [ ] Quickly backup taken and copied off the PC
- [ ] PC sleep disabled when plugged in; Docker starts on sign-in; Windows active hours set
- [ ] Ollama classifying test replies sensibly (send 5 fake replies between your own inboxes: interested / OOO / stop / wrong person / not now)

## 5. Quickly campaign settings (check all 6 campaigns)
- [ ] Open tracking **OFF**, click tracking **OFF**
- [ ] Plain text only; no images, attachments; **zero links** in step 1
- [ ] Every email < 125 words; opt-out line in every step; `[Your name]` and `[Postal address]` replaced
- [ ] Variants entered via Add Variant — no raw `{a|b}` spintax, no leftover `{{` in previews
- [ ] Stop on reply ON; stop on bounce ON
- [ ] Unsubscribe header ON, one-click unsubscribe OFF (Operator Guide §5 explains why)
- [ ] Campaign timezone + Mon–Fri send window set per Operator Guide §5
- [ ] Per-inbox daily limit = **5** (soft launch), never above 25
- [ ] Test Mode drill passed (variables fill, schedule inside window)

## 6. Leads & compliance
- [ ] Leads produced by `prep_leads.py` **with** MX checks (no `--skip-mx`)
- [ ] `needs_review=yes` rows reviewed or removed; Denmark default-excluded; Singapore volume under bulk thresholds
- [ ] Do-not-contact list exists (`leads/do-not-contact.csv`) and is applied
- [ ] First week's leads = best-fit Track A only (US/UK/AU, highest revenue estimates)
- [ ] At least 1 week of leads ready (see `capacity_planner.py`)

## 7. People & process
- [ ] Reply playbooks open and ready; you can answer replies within ~2 business hours of the prospect's morning
- [ ] Pipeline sheet created (date, brand, niche, country, track, stage)
- [ ] Pause rules understood (bounce > 3%, any complaint, seed ≤ 1/3 → pause that inbox)

---

**All ticked → GO:** Test Mode **OFF** ([how](../docs/OPERATOR_GUIDE.md#turning-test-mode-on-or-off)). Start only the Track A campaigns for the first 3 days, then add Track B.

**Any unticked → NO-GO:** fix, then re-run the whole gate.
