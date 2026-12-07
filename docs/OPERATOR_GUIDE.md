# Operator Guide — Scaelmedia Ops, A to Z

Written for someone who has never run Docker or touched DNS. Read it once top to bottom; afterwards use the **Daily routine** section.

---

## 1. What each piece does (plain English)

| Piece | Think of it as | Where it lives | Cost |
|---|---|---|---|
| **Outreach domains** (2–3 `.com`s) | Separate "storefronts" that send cold email so `scaelmedia.com` never gets a bad reputation | Cloudflare (DNS) | ~$10–12/yr each |
| **Google Workspace mailboxes** | The actual email accounts (e.g. `alex@getscaelmedia.com`). Quickly sends *through* them, using Google's servers | Google | ~$7–8.40/mailbox/mo |
| **Quickly** | The sequencer: holds your leads, sends each step at the right time, stops when someone replies, shows all replies in one inbox ("Unibox") | Docker on your PC | $0 |
| **PostgreSQL** | Quickly's filing cabinet (database) | Docker on your PC | $0 |
| **Cloudflare Tunnel** | A private, outbound-only pipe that gives Quickly a public `https://` address so "Sign in with Google" can return to it — without opening your router or revealing your home IP | Docker on your PC + Cloudflare | $0 |
| **Ollama** | A small AI model running on your PC that labels replies (Interested, OOO, etc.). No API bills, no data leaves your PC | Docker on your PC | $0 |
| **Python scripts** | Clean lead lists, check DNS, plan capacity | `scripts/` | $0 |
| **Klaviyo** | **Client work only.** Never used for your own prospecting | Client's account | Client pays |

**Why not just send from my PC directly?** Home internet IPs are on spam blocklists by default (Spamhaus PBL) and ISPs block port 25. Mail from them lands in spam or bounces. We send through Google instead — Quickly only tells Google *what* to send and *when*.

---

## 2. One-time setup order

1. **Install Docker Desktop** (https://www.docker.com/products/docker-desktop/) → run the installer → accept "Use WSL 2" → restart when asked → open Docker Desktop and wait until the bottom-left says **Engine running**.
2. In Docker Desktop: **Settings (gear icon) → General → tick "Start Docker Desktop when you sign in to your computer"** → Apply.
3. Follow the README **Quickstart** (creates `.env`, starts Quickly, creates your admin login).
4. **Turn Test Mode ON** (see below). Leave it on until [ops/prelaunch-gate.md](../ops/prelaunch-gate.md) is fully ticked.

### Turning Test Mode on or off
The prebuilt Quickly image hides the switch (it sits on a **Dev** settings tab that only development installs show), so set it from PowerShell in the `scaelmedia-ops` folder. Use `'true'` for ON, `'false'` for OFF:
```powershell
docker compose exec -T db psql -U quickly -d quickly -c "insert into app_setting (key, value) values ('test_mode', 'true') on conflict (key) do update set value = excluded.value"
```
Then restart Quickly so it reloads the setting:
```powershell
docker compose restart app
```
**Settings → System Health** shows whether Test Mode is active. Open and click tracking are per-campaign settings, and both are off by default; check them on every campaign.
5. Buy domains + set DNS: [CLOUDFLARE_DNS_SETUP.md](CLOUDFLARE_DNS_SETUP.md).
6. Tunnel + Google sign-in: [TUNNEL_AND_OAUTH_SETUP.md](TUNNEL_AND_OAUTH_SETUP.md).
7. Start warmup (Day 1): [WARMUP_28_DAY_PLAYBOOK.md](WARMUP_28_DAY_PLAYBOOK.md).
8. Set up the AI (section 4 below) and campaigns (section 5) during warmup — in Test Mode.

### Keep the PC awake (critical — sends only happen while it's on)
Your three send windows cover US, Europe and Asia-Pacific business hours, so across a day the PC will be sending at some point in your night.
1. Windows **Start → Settings → System → Power & battery** (desktop PCs: **Power**).
2. Open **Screen, sleep, & hibernate timeouts**.
3. Set **"When plugged in, put my device to sleep after"** → **Never**. (Screen turning off is fine.)
4. **Settings → Windows Update → Advanced options → Active hours** → set to the hours you're usually at the PC so updates don't reboot it mid-window. Docker and all containers restart on their own after a reboot once you sign in.

---

## 3. Lead pipeline

```
leads/raw/your-list.csv  ──►  prep_leads.py  ──►  leads/ready/track-a_americas.csv ... rejected.csv
```

1. Export leads into `leads/raw/` (create the folder). Column names: see the top of `scripts/prep_leads.py` or copy `scripts/sample_leads.csv`.
2. Run:
   ```powershell
   .venv\Scripts\python scripts/prep_leads.py leads/raw/your-list.csv
   ```
3. Read the summary. Open `leads/ready/rejected.csv` if the reject count looks high.
4. Any row with `needs_review = yes` is in a strict-consent market (Canada, Australia, NZ, Singapore, Denmark, Switzerland) and the email wasn't marked as found on the brand's own website. Check it by hand per [COMPLIANCE_13_MARKETS.md](COMPLIANCE_13_MARKETS.md) or drop those rows. To skip those markets entirely, add `--exclude-tier T3`.
5. The script keeps **one contact per brand per run** (the founder wins over `info@`). Held-back contacts are in `rejected.csv` as `same_brand_held_for_later`, so you can use them in a later run if the first contact doesn't answer.

What the script does **not** do: connect to mail servers to "verify" mailboxes. That probing from a home IP gets you blocklisted. Quickly's bounce protection plus small daily volumes handle the rest.

---

## 4. Local AI reply classification (Ollama)

1. Start it: `docker compose --profile ai up -d`
2. Download a small model (one time, ~2 GB):
   ```powershell
   docker compose exec ollama ollama pull llama3.2:3b
   ```
   (Slow PC or < 8 GB RAM? Use `qwen2.5:1.5b`. Strong PC with 16 GB+? `qwen2.5:7b` is more accurate.)
3. Quickly → **Settings → AI → Reply classifier** → provider **Ollama (Local)** → model `llama3.2:3b` → API key: type `ollama` (Quickly requires something in the box; Ollama ignores it) → **Test Connection** → then turn it on and Save. There is no server-address box: Quickly finds Ollama through `OLLAMA_HOST` in `docker-compose.yml`. The first test can take up to a minute while the model loads.
   Quickly only classifies replies that arrive after this is switched on; earlier replies stay unlabelled.

Quickly's labels vs. our playbook labels (`private/outreach/reply-playbooks.md`):

| Quickly label | Our bucket |
|---|---|
| `interested` | Interested / Send Pricing |
| `wrong_person` | Referral |
| `not_interested` | Not Now *or* hard No — read it, the AI can't tell "not now" from "never" |
| `out_of_office` | OOO — Quickly stops the sequence; re-add after their return date |
| `unsubscribed` | Unsubscribe — confirm they're blocked |
| `auto_reply` | Ignore |

The AI only sorts. **You read and answer every human reply yourself.**

---

## 4b. Outreach dashboard (Metabase)

Quickly reports per campaign. Metabase (free, runs on your PC) adds the breakdowns that tell you **which leads to prioritise**: reply, positive-reply and bounce rates by niche, country, track, send window, compliance tier, sequence step and variant, plus a "hot leads" list and a daily inbox bounce check.

There is **no open or click rate** on purpose: tracking pixels hurt deliverability and Apple Mail fakes opens. Replies are the signal.

**One-time setup**
1. `.env` needs `METABASE_DB_PASSWORD` and `ANALYTICS_RO_PASSWORD` (two long random strings, see `.env.example`).
2. Create Metabase's database and its read-only login (safe to re-run). In PowerShell, in the `scaelmedia-ops` folder:
   ```powershell
   $e = @{}; Get-Content .env | ForEach-Object { if ($_ -match '^([A-Z_]+)=(.*)$') { $e[$Matches[1]] = $Matches[2] } }; Get-Content scripts/metabase_roles.sql | docker compose exec -T db psql -U quickly -d quickly -v ON_ERROR_STOP=1 -v "mb_pass=$($e.METABASE_DB_PASSWORD)" -v "ro_pass=$($e.ANALYTICS_RO_PASSWORD)"
   ```
   You should see `CREATE ROLE`, `CREATE DATABASE` and four `GRANT` lines.
3. Start it (first download ~500 MB; it takes about a minute to boot):
   ```powershell
   docker compose --profile analytics up -d
   ```
4. Open http://localhost:3000 → create your Metabase login → at **Add your data** choose **I'll add my data later**.
5. **Admin settings → Databases → Add database → PostgreSQL**: display name `Quickly`, host `db`, port `5432`, database `quickly`, username `analytics_ro`, password = `ANALYTICS_RO_PASSWORD` from `.env` → Save.
6. Build the dashboard from the queries in [`ops/metabase/`](../ops/metabase/): **+ New → SQL query** → pick `Quickly` → paste → where the query has `{{since}}`, set that variable's type to **Date** → Save. Then **+ New → Dashboard**, add the questions, and add a **Date picker** filter wired to each question's `since` variable.

The read-only login can see campaigns, leads, sent-email log and replies only. It cannot read Gmail/Microsoft sign-in tokens, Quickly settings or API keys, user logins, or mailbox contents.

**Reading it**
| Number | Healthy | Act when |
|---|---|---|
| Bounce rate | under 2% | over 3% on an inbox → pause that inbox today ("Inbox health" says PAUSE) |
| Reply rate | 2–5%+ | under 1% after ~200 leads in a segment → change the list or the step-1 copy |
| Positive share of replies | 30–50% | low → the offer or the audience is off; compare segments |

Wait for ~100 leads in a segment before trusting its rates; with 5–10 leads one reply swings the number by 10–20 points. The test campaign's rows show up too until you delete that campaign in Quickly.

---

## 5. Quickly campaign setup (do this during warmup, in Test Mode)

### Inboxes
Quickly → **Inboxes → Connect Gmail** → sign in as each outreach mailbox. For each inbox set the **daily limit** per the ramp in `capacity_planner.py` (starts at 5). **Quickly defaults new inboxes to 50/day, double our hard max of 25, so change it on every inbox you connect** and turn on warm-up ramp/jitter if offered.

Also set **minutes between emails** on each inbox. Quickly's default of 5 puts a whole day's sends in the first half hour of the window, which looks automated. Use roughly *send window in minutes ÷ daily limit*: a 7-hour window at 20/day is about 20 minutes.

### Six campaigns (Track × time-zone window)
| Campaign name | Leads file | Sequence | Campaign timezone | Send window |
|---|---|---|---|---|
| A – Americas | `track-a_americas.csv` | track-a-founder-direct | America/Chicago | Mon–Fri 09:00–16:00 |
| A – UK/EU/MENA | `track-a_emea.csv` | track-a-founder-direct | Europe/London | Mon–Fri 08:30–16:00 |
| A – APAC | `track-a_apac.csv` | track-a-founder-direct | Australia/Sydney | Mon–Fri 09:30–16:00 |
| B – Americas | `track-b_americas.csv` | track-b-general-inbox | America/Chicago | Mon–Fri 09:00–16:00 |
| B – UK/EU/MENA | `track-b_emea.csv` | track-b-general-inbox | Europe/London | Mon–Fri 08:30–16:00 |
| B – APAC | `track-b_apac.csv` | track-b-general-inbox | Australia/Sydney | Mon–Fri 09:30–16:00 |

Why these zones: Chicago 9–4 lands in business hours from New York to California. London 8:30–4 covers UK/Ireland and lands 9:30–5 in Amsterdam/Stockholm/Oslo/Copenhagen/Zurich (Dubai is later in its day but still within business hours). Sydney 9:30–4 covers Australia/NZ; Singapore gets mornings. If Singapore becomes a big share, make a separate campaign on `Asia/Singapore`.

### Settings for every campaign — check each one
- **Open tracking: OFF. Click/link tracking: OFF.** (Quickly offers both; we use neither.)
- **Plain text** body, no HTML template, no images.
- **Stop on reply: ON.** Stop on bounce: ON.
- Do **not** add an unsubscribe *link* in step 1 — the opt-out is a line of text ("reply 'no'"). See the sequences.
- **Unsubscribe header: ON. One-click unsubscribe: OFF.** The header is hidden in the email; Gmail and Outlook turn it into their own "Unsubscribe" button. Quickly v2.8.2 only answers that link when it is opened in a browser. The one-click version (Gmail calls the link in the background) gets an error back, so leaving one-click on makes the button fail and the prospect hits "Report spam" instead. Re-test after any Quickly update: `curl.exe -X POST https://ops.<domain>/u/test` should answer 404, not 405.
- Variants: paste the A/B versions from `private/outreach/sequences/` with **Add Variant**. Quickly does not document spintax, so never paste `{this|that}` — it would be sent literally.
- Variables used in our copy: `{{greeting}}`, `{{company}}`, `{{founder_ref}}`, `{{niche_hook}}`, `{{first_name}}`. These come from the CSV columns `prep_leads.py` creates.
- Steps: 4 steps, waits of 3 / 4 / 6 days (see sequence files).

### How Quickly times follow-ups
Checked against Quickly's queue on 2 December 2026.
- **Waits count sending days, not calendar days.** With Mon–Fri sending, "+3" after a Thursday is the next Tuesday. The 3 / 4 / 6 sequence takes about 3 weeks from step 1 to step 4, not 13 days.
- **Quickly plans every step when a lead is added.** The campaign view shows all four dates straight away.
- **Follow-ups never break the daily limit.** If an inbox is already full on a follow-up's date, Quickly moves the follow-up to the next sending day, so its gap stretches. As a rule of thumb, an inbox only starts about *daily limit ÷ 4* new leads a day once follow-ups are flowing. Add more leads than that and the waits drift.
- **Waits are whole days only.** A wait of 0 sends the next step the same day, as soon as the inbox's minutes-between-emails allows. Use that only for tests, never on real prospects.
- **Pausing a campaign clears its queue.** Unpausing plans the queue again from that day.
- **Quickly doesn't know public holidays.** It will send on 25 December if that's a weekday. See the weekly routine.

### Test Mode drill (before the gate)
With Test Mode ON, import `leads/ready` files made from `scripts/sample_leads.csv --skip-mx`, launch a campaign, and check in the campaign view that: variables fill in correctly, no `{{` is left over, sends are scheduled only inside the window, and no tracking is shown.

---

## 6. Daily routine (15–30 minutes)

**Morning (your time)**
1. Docker Desktop: all containers green (`docker compose ps` should show `running`/`healthy`).
2. Quickly → **System health**: inbox tokens OK, AI OK.
3. **Unibox**: answer every human reply within a few hours using `private/outreach/reply-playbooks.md`. Speed wins deals.
4. Check yesterday's numbers per inbox: sent, bounced, replies (Metabase → **Outreach performance → Inbox health**). **Pause rules** are in the warmup playbook — a bounce rate over 3% or any spam complaint means stop that inbox today.

**Weekly (Friday, 30 min)**
1. `.venv\Scripts\python scripts/audit_dns.py` — everything PASS.
2. Seed test: send one normal email from each outreach inbox to your personal Gmail, Outlook.com and Yahoo — did it land in Inbox?
3. Blacklist check: https://mxtoolbox.com/blacklists.aspx for each outreach domain.
4. Google Postmaster Tools: domain reputation (once there's enough volume to show data).
5. Quickly → Settings → **Backup** (download a copy off the PC as well).
6. Top up `leads/ready` to cover next week (capacity planner tells you how many). Use Metabase's **Segments** table to put the best-replying niches and countries first.
7. Holidays: check next week for public holidays in each campaign's region (24–26 Dec, 1 Jan, US Thanksgiving, Easter, bank holidays). Pause that campaign the day before and unpause it after. Steps due in that time move to after the holiday.

**Monthly**
- Updates: Quickly and Metabase are pinned to exact versions in `docker-compose.yml`, so `docker compose pull` alone changes nothing. To update, back up first, read the release notes, change the version tag, then run `docker compose pull` and the start command. Never update mid-week while campaigns are sending.
- Delete non-responders older than 12 months from Quickly (privacy hygiene) but keep the unsubscribe/suppression list forever.

---

## 7. Troubleshooting

| Symptom | Fix |
|---|---|
| `http://localhost:8000` won't load | Is Docker Desktop running? `docker compose ps`. Then `docker compose logs app --tail 50`. |
| "POSTGRES_PASSWORD" error on start | You didn't fill `.env`. |
| Tunnel URL shows Cloudflare **Error 1033** | The tunnel container isn't running: `docker compose --profile tunnel up -d`. |
| Google says `redirect_uri_mismatch` | The URL in Google Cloud doesn't exactly match `BASE_URL` + `/oauth/google/callback`. See tunnel guide. |
| Inbox shows token error | Reconnect it in Quickly → Inboxes. |
| Replies not appearing | Settings → Gmail Sync; check System health; check the PC didn't sleep. |
| Lots of bounces | Stop the campaign, check that list's source, re-run `prep_leads.py` without `--skip-mx`. |

Never run `docker compose down -v` — `-v` deletes the database.
