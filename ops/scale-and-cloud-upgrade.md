# Scale & Cloud Upgrade Roadmap

Principle: **spend money only when a trigger is hit.** Until then the $0 local stack is enough.

## Stage 0 — Now (pre-revenue)
Local PC, Docker, 2–3 outreach domains, 4–9 Google Workspace mailboxes, manual/self-hosted warmup. Monthly cost ≈ mailboxes only.

## Stage 1 — After Client #1 signs
| Trigger | Upgrade | Approx. cost |
|---|---|---|
| PC sleeps/reboots cause missed send windows, or you travel | Move Quickly + Postgres to a small cloud VM (2 vCPU / 4 GB, e.g. Hetzner/DigitalOcean) using the same `docker-compose.yml`; keep the tunnel (no public ports) | ~$5–25/mo |
| Ollama too slow/heavy on the VM | Keep Ollama on your PC via a second tunnel, or switch Quickly's AI provider to a cheap hosted model | $0–5/mo |
| Manual warmup > 20 min/day or seed placement stuck at 2/3 | Paid warmup network for all inboxes | ~$15–40/mo |
| You need > 150 cold emails/day | Add domain #4–5 + 2–3 mailboxes each; start each on the 28-day playbook **before** you need it | ~$10/yr per domain + mailboxes |
| Client delivery needs a second person | Contractor designer/copywriter; Slack + shared drive permissions | variable |

**Do first after Client #1:** move to a VM (reliability), and buy + start warming the next 2 domains (lead time is 4 weeks).

## Stage 2 — 3+ clients
| Trigger | Upgrade |
|---|---|
| Pipeline tracking in a sheet becomes messy | Free/cheap CRM (e.g. HubSpot free, Attio, Pipedrive) fed by Quickly webhooks (`lead.interested`, `lead.replied`) |
| Lead sourcing takes > 5 h/week | Paid lead/technographic data source; keep running everything through `prep_leads.py` |
| Need managed backups | Automated nightly Quickly backups to cloud storage (Backblaze B2/S3) |
| Multiple people in Quickly | Invite users from Quickly Settings; keep Cloudflare Access policy updated |

## Stage 3 — 6+ clients
- Consider a dedicated sending-infrastructure provider or a paid sequencer if Quickly maintenance costs you more time than it saves.
- Separate Workspace tenants per 2–3 outreach domains to limit blast radius.
- Formal privacy policy page on scaelmedia.com + documented LIA + data processing agreement template for clients.

## Never, at any stage
- Self-hosted SMTP on a home or cheap VPS IP (Port 25)
- Cold outreach from `scaelmedia.com`
- Cold leads in Klaviyo
- Open/click tracking on cold email
- Exceeding 25 emails/inbox/day "just this once"
