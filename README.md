# Scaelmedia Ops

Self-hosted cold outreach and client-delivery system for Scaelmedia, a Klaviyo email and SMS retention agency for Shopify brands. It runs on one Windows PC under Docker Compose, has no software subscriptions, and is built around the ways cold email usually goes wrong: blocklisted home IPs, the brand domain's reputation, tracking pixels, unverified lists, and sending at 3 a.m. in the prospect's time zone.

All lead data in this repo is synthetic (`.example` domains). The live email copy, reply scripts and pricing are kept in a separate private repository; see [outreach/README.md](outreach/README.md).

```mermaid
flowchart LR
    CSV[Raw lead CSV] --> PREP[prep_leads.py<br/>syntax, MX, ICP filters,<br/>track + time-zone split]
    PREP --> Q[Quickly sequencer<br/>Docker + Postgres]
    Q -->|Gmail API / Microsoft Graph<br/>OAuth, no port 25| P[Prospect]
    P -->|reply| Q
    Q --> AI[Ollama, local<br/>reply classification]
    Q -.read-only.-> MB[Metabase<br/>reply + bounce rates<br/>by segment and step]
    CF[Cloudflare Tunnel + Access] -->|HTTPS for OAuth callbacks,<br/>no open router ports| Q
    DNS[audit_dns.py] -.checks.-> D[Outreach domains<br/>MX, SPF, DKIM, DMARC, 301]
```

## What's in it

**Infrastructure** ([docker-compose.yml](docker-compose.yml))
- [Quickly](https://github.com/AbdelftahZowail/Quickly) (MIT, self-hosted sequencer) and PostgreSQL. Quickly listens on `127.0.0.1` only and Postgres isn't published at all.
- Optional profiles: `tunnel` runs `cloudflared` so Google and Microsoft OAuth can call back over HTTPS without port forwarding, `ai` runs Ollama for reply classification with no API costs, and `analytics` runs Metabase for reply, positive-reply and bounce rates by niche, country, track, sequence step and inbox. Metabase reads Quickly's database through a login limited to an allowlist of tables, so it never sees OAuth tokens or settings ([queries](ops/metabase/)).
- No mail server. Mail leaves through Google Workspace or Microsoft 365 APIs, because residential IPs are on the Spamhaus PBL and ISPs block port 25.

**Scripts** ([scripts/](scripts/), Python standard library + `dnspython`)
- `prep_leads.py` turns a raw lead list into Quickly-ready CSVs. It checks syntax and MX records without connecting to any mail server, rejects disposable, free-mail and blocked role addresses, and applies the ICP filters (Klaviyo detected, niche, 13 countries, revenue floor, product added in the last 9 months). It routes founders to Track A and `info@`/`hello@` inboxes to Track B, keeps one contact per brand with the founder winning, and buckets leads into three send windows (Americas, UK/EU/MENA, APAC). Each lead gets a compliance tier, and a do-not-contact list is applied on every run.
- `audit_dns.py` grades MX, SPF (single record, `all` qualifier, lookup count), DKIM, DMARC (policy, reporting) and the 301 redirect to the brand domain. It refuses to run if the brand domain is listed as an outreach domain.
- `capacity_planner.py` prints the warmup ramp and prospect throughput, and refuses settings above 25 emails per inbox per day or 3 inboxes per domain.
- `test_scripts.py` is an `assert`-based self-check of the above (classification, ICP filters, dedupe precedence, tier exclusion, do-not-contact, SPF/DMARC grading, ramp maths) that runs offline.

**Runbooks** ([docs/](docs/), [ops/](ops/), [klaviyo-delivery/](klaviyo-delivery/))
- Step-by-step Cloudflare DNS, tunnel and OAuth setup written for a non-technical operator.
- A 28-day warmup with numeric pause triggers, and a B2B compliance guide for the 13 target markets (CAN-SPAM, CASL, PECR/GDPR, Spam Act and others).
- A go/no-go checklist that has to pass before Quickly's Test Mode is switched off, and a trigger-based upgrade roadmap.
- Client delivery SOPs: retention audit, standard Klaviyo flow architecture, onboarding, and weekly and bi-weekly reporting. These are kept strictly apart from outreach, because cold leads in Klaviyo break its acceptable use policy.

## Try it

Needs Docker Desktop and Python 3.12.

```powershell
py -3.12 -m venv .venv
.venv\Scripts\python -m pip install -r scripts/requirements.txt
.venv\Scripts\python scripts/test_scripts.py
.venv\Scripts\python scripts/prep_leads.py scripts/sample_leads.csv --skip-mx
.venv\Scripts\python scripts/capacity_planner.py --domains 2 --inboxes-per-domain 2
```

On the 10-row sample, `prep_leads.py` keeps 5 leads and rejects 5, one for each planted problem:

```
Input rows: 10  ->  ready: 5  rejected: 5
  track-a_americas.csv     1 leads  (0 need compliance review)
  track-a_emea.csv         1 leads  (0 need compliance review)
  track-a_apac.csv         1 leads  (1 need compliance review)
  track-b_americas.csv     1 leads  (0 need compliance review)
  track-b_emea.csv         1 leads  (0 need compliance review)
  rejected.csv by reason: below_revenue_floor=1, country_not_in_icp=1,
    free_mailbox_not_work_email=1, inactive_store=1, same_brand_held_for_later=1
```

To start the sequencer, copy `.env.example` to `.env`, fill in `POSTGRES_PASSWORD` and `QUICKLY_SECRET_KEY`, then:

```powershell
docker compose up -d
docker compose logs app | Select-String "Setup code"
```

Open http://localhost:8000, create the admin account with the setup code (username: letters, numbers, `-` and `_` only), and turn **Test Mode** on ([how](docs/OPERATOR_GUIDE.md#turning-test-mode-on-or-off); the prebuilt image hides the switch). The tunnel, Google OAuth, domains and warmup are covered, in order, in the [operator guide](docs/OPERATOR_GUIDE.md).

## Costs

| Item | Cost |
|---|---|
| Quickly, PostgreSQL, Ollama, cloudflared, scripts | $0, open source, runs locally |
| Cloudflare DNS, Tunnel, Access, DMARC reports | $0 on the free plan |
| Outreach domains (2–3 `.com`s) | ~$10–12 each per year |
| Google Workspace mailboxes (2–3 per domain) | ~$7–8.40 each per month; the one recurring cost |

## Guardrails

These are enforced in code where possible and listed in [CLAUDE.md](CLAUDE.md) for AI-assisted changes.

- `scaelmedia.com` never sends cold email; only separate outreach domains that 301-redirect to it do.
- No open or click tracking, and no links in step 1. Every email is plain text, under 125 words, with an opt-out line.
- At most 25 emails per inbox per day including follow-ups, and 2–3 inboxes per domain.
- Leads are cleaned without SMTP probing.
- Klaviyo is used only for clients' opted-in lists.

## Status

The scripts, Compose stack and runbooks are complete, and the scripts are tested against the sample data and live DNS. The sending side has not run against real mailboxes yet: domains and warmup are in progress, and Quickly stays in Test Mode until [ops/prelaunch-gate.md](ops/prelaunch-gate.md) passes.

## Licence

[MIT](LICENSE)
