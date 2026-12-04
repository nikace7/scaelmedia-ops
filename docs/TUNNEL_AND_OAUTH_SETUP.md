# Cloudflare Tunnel + Google / Microsoft OAuth

**Why:** when you click "Connect Gmail" in Quickly, Google sends your browser back to a public `https://` address. Your PC doesn't have one. A Cloudflare Tunnel gives it one (e.g. `https://ops.outreach-domain-1.com`) by making an *outgoing* connection to Cloudflare — no router port forwarding, your home IP stays hidden.

You need: one outreach domain already active on Cloudflare ([CLOUDFLARE_DNS_SETUP.md](CLOUDFLARE_DNS_SETUP.md)), Quickly running (`docker compose up -d`).

Throughout, replace `outreach-domain-1.com` with your real domain. We'll use the address **`ops.outreach-domain-1.com`**.

---

## Part A — Create the tunnel (≈10 min)

1. https://dash.cloudflare.com → left sidebar **Zero Trust**. First time: pick a team name (anything, e.g. `scaelmedia`) and choose the **Free** plan. Cloudflare may ask for a card to activate the free plan; it isn't charged on Free.
2. In Zero Trust: **Networks → Tunnels → Create a tunnel** → choose **Cloudflared** → name it `scaelmedia-pc` → **Save tunnel**.
3. On "Install and run a connector" click the **Docker** tab. You'll see a command like
   `docker run cloudflare/cloudflared:latest tunnel --no-autoupdate run --token eyJhIjoi...`
   **Don't run it.** Copy only the long text after `--token ` (starts with `eyJ`).
4. Open `.env` in Notepad → paste it after `CLOUDFLARE_TUNNEL_TOKEN=` → save. (This token = full control of the tunnel. Never share or commit it.)
5. In PowerShell, in the `scaelmedia-ops` folder:
   ```powershell
   docker compose --profile tunnel up -d
   ```
6. Back in Cloudflare, the connector at the bottom of the page should show **Connected / Healthy** within a minute → **Next**.
7. **Route traffic / Public hostname** (newer screens call it **Published application routes**):
   - Subdomain: `ops`
   - Domain: `outreach-domain-1.com`
   - Path: *(empty)*
   - Service Type: **HTTP**
   - URL: `app:8000`   ← the name of the Quickly container, not localhost
   → **Save** / **Complete setup**.
8. Edit `.env`:
   ```
   BASE_URL=https://ops.outreach-domain-1.com
   CORS_ORIGINS=https://ops.outreach-domain-1.com,http://localhost:8000
   ```
   Then apply it:
   ```powershell
   docker compose --profile tunnel up -d
   ```
9. Open `https://ops.outreach-domain-1.com` — you should see the Quickly login. ✅

From now on, use the `https://ops...` address for Quickly (not localhost) so logins and OAuth match.

---

## Part B — Lock the door with Cloudflare Access (strongly recommended)

Without this, anyone who guesses the URL sees your Quickly login page. Access adds a Cloudflare email-code check in front.

1. Zero Trust → **Access → Applications → Add an application → Self-hosted**.
2. Name `Quickly`; Session duration `1 month`; **Add public hostname**: subdomain `ops`, domain `outreach-domain-1.com`.
3. **Add policy**: name `Owner`, Action **Allow**, Include → **Emails** → your personal email. Save.
4. Login methods: leave **One-time PIN** on. Save the application.
5. Test in a private window: you should get a Cloudflare "enter your email" screen, then a code by email, then Quickly.
6. **Let prospects unsubscribe without a login (required).** Every email's unsubscribe link is `https://ops.outreach-domain-1.com/u/<code>`. A prospect can't pass your email-code check, so without this step the link hits a Cloudflare login and the unsubscribe fails.
   - **Access → Applications → Add an application → Self-hosted**, name `Quickly unsubscribe`.
   - **Add public hostname**: subdomain `ops`, domain `outreach-domain-1.com`, path `u/*`.
   - **Add policy**: name `Anyone`, Action **Bypass**, Include → **Everyone**. Save.
   - Check: in a private window, open `https://ops.outreach-domain-1.com/u/test`. It worked if you see Quickly's own "link not found" page with no Cloudflare login. Then open `https://ops.outreach-domain-1.com` in the same window: it must still ask for the email code. If it doesn't, the path in the bypass app is wrong (it should be `u/*`, not empty).

OAuth still works: Google and Microsoft redirect *your* browser, which already passed Access.
Only if you later turn on real-time sync, add the same kind of **Bypass → Everyone** application for the path the provider calls, because their servers can't log in: `api/unibox/gmail/push` for Gmail push (Google Pub/Sub), `api/office365/graph-webhook/notifications` for Microsoft.

---

## Part C — Google OAuth for Gmail inboxes (≈15 min)

Do this **signed in as the admin of your outreach Google Workspace** (not a personal @gmail.com). That lets you mark the app **Internal**: no Google review, no "unverified app" warning, and tokens don't expire every 7 days.

1. Go to https://console.cloud.google.com → top bar project picker → **New project** → name `scaelmedia-quickly` → Location should show your outreach domain's organization → **Create**. Make sure the new project is selected in the top bar.
2. Left menu (☰) **APIs & Services → Library** → search **Gmail API** → click it → **Enable**.
3. Left menu **Google Auth Platform** (older screens: *OAuth consent screen*) → **Get started**:
   - App name `Scaelmedia Quickly`, support email = your admin address → Next
   - **Audience: Internal** → Next
   - Contact email → Next → agree → **Create**.
4. **Google Auth Platform → Clients → Create client**:
   - Application type **Web application**, name `quickly`
   - **Authorized redirect URIs → Add URI**, add both, exactly:
     - `https://ops.outreach-domain-1.com/oauth/google/callback`
     - `https://ops.outreach-domain-1.com/oauth/app/google/callback`
   - **Create**. Copy the **Client ID** and **Client secret** shown.
5. `.env`:
   ```
   GOOGLE_CLIENT_ID=....apps.googleusercontent.com
   GOOGLE_CLIENT_SECRET=GOCSPX-....
   ```
   Apply:
   ```powershell
   docker compose --profile tunnel up -d
   ```
6. Quickly → **Inboxes → Connect Gmail** → pick each outreach mailbox → **Allow**. Each should show as connected/healthy.

If you see **"Access blocked: admin_policy_enforced"**: admin.google.com → **Security → Access and data control → API controls → Manage Third-Party App Access** → find `Scaelmedia Quickly` (or add it by its Client ID) → set **Trusted**.

---

## Part D — Microsoft 365 inboxes (only if you use them)

1. https://entra.microsoft.com → **Applications → App registrations → New registration**. Name `Scaelmedia Quickly`; Supported account types: **Accounts in this organizational directory only**; Redirect URI: platform **Web**, `https://ops.outreach-domain-1.com/oauth/office365/callback` → Register.
2. **Authentication → Add URI** → `https://ops.outreach-domain-1.com/oauth/app/microsoft/callback` (for "Sign in with Microsoft" on Quickly's login page; note `microsoft`, not `office365`) → Save.
3. **Certificates & secrets → New client secret** → 24 months → copy the **Value** immediately.
4. **API permissions → Add a permission → Microsoft Graph → Delegated** → add `Mail.Send`, `Mail.ReadWrite`, `offline_access`, `User.Read` → **Grant admin consent**.
5. `.env`: `OFFICE365_CLIENT_ID` = Application (client) ID, `OFFICE365_CLIENT_SECRET` = the secret Value, `OFFICE365_TENANT_ID` = Directory (tenant) ID. Restart as above, then Quickly → Inboxes → Connect Office 365.
6. Calendar reminder for 23 months from now: rotate the secret.

---

## Troubleshooting

| What you see | Meaning / fix |
|---|---|
| Cloudflare **Error 1033** | Tunnel container not running → `docker compose --profile tunnel up -d`, then `docker compose logs cloudflared --tail 30` |
| Cloudflare **502 Bad Gateway** | Tunnel works but the route is wrong — Service must be `HTTP` + `app:8000` |
| Google **redirect_uri_mismatch** | The URI in Google ≠ `BASE_URL` + path. Check `https`, no trailing slash, exact subdomain |
| Google "This app is blocked" / "unverified" | You created the project with a personal Gmail account or chose External. Redo Part C as the Workspace admin with **Internal** |
| Quickly logs you out after every restart | `QUICKLY_SECRET_KEY` empty in `.env` |
| Got redirected to scaelmedia.com instead of Quickly | Your 301 rule is catching `ops.` — use the hostname filter in DNS guide Step 5 |
