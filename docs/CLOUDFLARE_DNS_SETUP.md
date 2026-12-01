# Cloudflare DNS Setup — Outreach Domains

Goal: 2–3 outreach domains that (a) authenticate perfectly (MX, SPF, DKIM, DMARC) and (b) send anyone who visits them to `scaelmedia.com` with a permanent 301 redirect. `scaelmedia.com` itself is **never** used for cold email.

> Dashboard menus move around occasionally. If a name below doesn't match exactly, use the search bar at the top of the Cloudflare dashboard and type the item name.

---

## Step 0 — Pick and buy the domains

Rules:
- `.com` only, close to the brand, no hyphens, no numbers. Examples: `getscaelmedia.com`, `scaelmediahq.com`, `tryscaelmedia.com`, `scaelmedia.co` ✗ (not .com).
- Check the name has no bad history: paste it into https://mxtoolbox.com/blacklists.aspx and search it on https://web.archive.org — skip it if it was a spam/adult/pharma site.

Buy at **Cloudflare Registrar** (at-cost pricing, DNS is set up automatically):
1. Log in at https://dash.cloudflare.com → left sidebar **Domain Registration → Register Domains**.
2. Search the name → **Purchase** → turn **Auto-renew ON** → complete checkout.
3. It appears under **Websites / Domains** in a few minutes.

Already bought it elsewhere? **Add a domain** → type it → choose the **Free** plan → Cloudflare shows two nameservers → paste them at your registrar's "Nameservers" setting → wait until Cloudflare emails "your domain is now active" (minutes to 24h).

---

## Step 1 — Mailboxes: one separate Google Workspace for outreach

Use a **separate** Google Workspace account (separate billing, separate admin) for outreach — not the one that handles `scaelmedia.com` mail. If Google ever suspends the outreach account, your client email keeps working.

1. Go to https://workspace.google.com → **Get started** → Business Starter → when asked "Does your business have a domain?" choose **Yes** and enter outreach domain #1.
2. Create the admin user (e.g. `admin@outreach-domain-1.com`).
3. Google asks you to **verify the domain**. If it offers **"Sign in to Cloudflare"**, use it (it adds the record for you). Otherwise it gives you a `google-site-verification=...` TXT value — add it as described in Step 2, then click **Verify**.
4. Add domains #2 and #3: **Admin console (admin.google.com) → Account → Domains → Manage domains → Add a domain** → choose **Secondary domain** (NOT "alias") → verify each the same way.
5. Create 2–3 users per domain: **Directory → Users → Add new user**. Use real-looking names (e.g. `alex@`, `alex.k@`) — a real person (you) behind each. Upload a profile photo for each.
6. Admin account itself does **not** send cold email.

Budget alternative: Microsoft 365 Business Basic works the same way with Quickly (records in the appendix). Zoho Mail **free** does not work (no IMAP/SMTP for automation).

---

## Step 2 — DNS records for EACH outreach domain

In Cloudflare: click the domain → left sidebar **DNS → Records** → **Add record**. For each row below, choose the Type, fill Name and Content, and click **Save**.

| # | Type | Name | Content / Value | Priority | Proxy |
|---|---|---|---|---|---|
| 1 | MX | `@` | `smtp.google.com` | 1 | (n/a) |
| 2 | TXT | `@` | `v=spf1 include:_spf.google.com ~all` | | (n/a) |
| 3 | TXT | `google._domainkey` | *long value from Google — Step 3* | | (n/a) |
| 4 | TXT | `_dmarc` | `v=DMARC1; p=none; adkim=s; aspf=s; rua=mailto:YOUR-REPORT-ADDRESS` — see Step 4 | | (n/a) |
| 5 | A | `@` | `192.0.2.1` | | **Proxied (orange cloud ON)** |
| 6 | CNAME | `www` | `@` (Cloudflare shows it as your domain) | | **Proxied (orange cloud ON)** |
| 7 | TXT | `@` | `google-site-verification=...` (only if Google gave you one) | | (n/a) |

Notes:
- **Only ONE SPF record per domain.** If a `v=spf1` TXT already exists, edit it instead of adding a second one.
- `192.0.2.1` is a reserved "nowhere" address. It's fine: with the orange cloud on, Cloudflare answers visitors itself and the redirect rule (Step 5) sends them to `scaelmedia.com`.
- If Cloudflare auto-imported any old MX/TXT records when you added the domain, delete the old MX ones so only `smtp.google.com` remains.

---

## Step 3 — Turn on DKIM in Google

1. **admin.google.com → Apps → Google Workspace → Gmail → Authenticate email**.
2. Pick the domain from the dropdown → **Generate new record** → key length **2048** → prefix (selector) **google** → **Generate**.
3. Copy the **TXT record value** (starts `v=DKIM1; k=rsa; p=...`). In Cloudflare add record #3 from the table: Type TXT, Name `google._domainkey`, paste the value → Save.
4. Wait ~10–30 minutes, go back to the Google screen and click **Start authentication**. Status should change to **"Authenticating email with DKIM"**.
5. Repeat for every outreach domain (choose each in the dropdown).

---

## Step 4 — DMARC with free Cloudflare reports

1. In Cloudflare, open the domain → left sidebar **Email → DMARC Management** → **Enable DMARC Management**.
2. Cloudflare offers to add/update the `_dmarc` record with its own `rua=` report address. Accept. Then edit the `_dmarc` record so it reads:
   `v=DMARC1; p=none; adkim=s; aspf=s; rua=mailto:<the cloudflare address it added>`
3. **After 14 days** of clean reports (Email → DMARC Management shows Google as a passing source and no unknown senders), change `p=none` → `p=quarantine`. Gmail/Yahoo require at least `p=none` for bulk senders; `quarantine` signals you're serious.

---

## Step 5 — 301 redirect the outreach domain to scaelmedia.com

1. Open the outreach domain in Cloudflare → left sidebar **Rules → Overview** → **Create rule → Redirect Rule**.
2. Rule name: `to scaelmedia`.
3. **If incoming requests match…** → choose **Custom filter expression** → Field **Hostname** · Operator **is in** · Value: add `outreach-domain-1.com` and `www.outreach-domain-1.com` (your real domain).
   *Why not "All incoming requests"?* That would also redirect the tunnel address `ops.outreach-domain-1.com` and break Quickly's login.
4. **Then…** Type **Static**, URL `https://scaelmedia.com`, Status code **301**, tick **Preserve query string** → **Deploy**.
5. Test: open `http://outreach-domain-1.com` and `https://www.outreach-domain-1.com` in a private window — both should land on `scaelmedia.com`.

---

## Step 6 — The brand domain `scaelmedia.com` (protect it)

`scaelmedia.com` keeps its normal website + client mailbox. Make sure it is locked down so nobody (including a misconfigured tool) can spoof it:
- One SPF record listing **only** your client-mail provider, ending in `-all`.
- DKIM on for that provider.
- DMARC `p=quarantine` (later `p=reject`) with a `rua` report address (Cloudflare DMARC Management works here too).
- Never add Quickly, cold-email tools, or outreach mailboxes to its SPF.

> ⚠️ When this repo was created (2026-12-01), `scaelmedia.com` returned **NXDOMAIN** — it doesn't resolve at all, so it has no website, MX, SPF, DKIM or DMARC on the public internet. Check that the domain is registered in your name and not expired, and that its nameservers point to Cloudflare. Then set up the website, client mailbox and the records above **before** any outreach goes out: every outreach domain 301-redirects here, so prospects who check you out would otherwise hit a dead domain.

---

## Step 7 — Verify

```powershell
.venv\Scripts\python scripts/audit_dns.py
```
Every line should be `PASS` (DMARC shows `WARN` while `p=none` — expected for the first 2 weeks). Also send one email from each mailbox to https://www.mail-tester.com and aim for 9/10+.

---

## Appendix — Microsoft 365 instead of Google

Copy the exact values from **Microsoft 365 admin center → Settings → Domains → (domain) → DNS records**; they look like:

| Type | Name | Value |
|---|---|---|
| MX | `@` | `<domain-with-dashes>.mail.protection.outlook.com` (priority 0) |
| TXT | `@` | `v=spf1 include:spf.protection.outlook.com ~all` |
| CNAME | `selector1._domainkey` | value shown in **Microsoft Defender portal → Email & collaboration → Policies → Email authentication settings → DKIM** |
| CNAME | `selector2._domainkey` | same place |
| CNAME | `autodiscover` | `autodiscover.outlook.com` |
| TXT | `_dmarc` | same as Google section |

Set the two DKIM CNAMEs to **DNS only (grey cloud)**, then enable DKIM signing in Defender. Set `DKIM_SELECTORS=selector1,selector2` in `.env` for the audit.
