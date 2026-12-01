# Klaviyo Client Delivery

This folder is how Scaelmedia delivers for **paying clients** inside **their** Klaviyo accounts, to **their opted-in** subscribers.

## The wall between outreach and delivery
| | Outreach (`outreach/`, Quickly) | Delivery (this folder, Klaviyo) |
|---|---|---|
| Who receives | Cold prospects (business contacts) | Client's opted-in customers/subscribers |
| Sent from | Outreach domains via Google Workspace | Client's own sending domain in Klaviyo |
| Tool | Quickly | Klaviyo (client's account) |
| Lists | `leads/` | Never leave Klaviyo |

**Never:** import prospects into any Klaviyo account (violates Klaviyo's Acceptable Use Policy and can get the client's account suspended); use a client's Klaviyo, list or data for Scaelmedia's own marketing; send client email from Scaelmedia's outreach domains.

## Client lifecycle
1. **Teardown** (free, pre-sale) → [retention-audit-checklist.md](retention-audit-checklist.md) Part 1
2. **Signed** → [client-onboarding-sop.md](client-onboarding-sop.md) (access, assets, baseline)
3. **Weeks 1–2: full audit** → [retention-audit-checklist.md](retention-audit-checklist.md) Part 2
4. **Weeks 2–6: flow rebuild** → [core-flows-blueprint.md](core-flows-blueprint.md); campaigns start in week 2 at plan volume
5. **Ongoing:** campaigns per plan (12 / 16–24 / 30+ per month), A/B tests, list growth, deliverability, SMS
6. **Reporting:** weekly update + bi-weekly strategy call → [reporting-template.md](reporting-template.md)

## Monthly volume by plan
| Plan | Emails/mo | Typical rhythm |
|---|---|---|
| Starter | 12 | 3/week |
| Core | 16 / 20 / 24 | 4–6/week |
| Scale | 30+ | ~7+/week, more segmentation |

Flows, SMS and pop-ups are included on all plans; only campaign email volume changes.

## Folder conventions (per client, outside this repo)
Keep client files in a shared drive folder `Clients/<Brand>/` with: `01-access`, `02-brand-assets`, `03-audit`, `04-flows`, `05-campaigns/<YYYY-MM>`, `06-reports`. Client data and credentials never go in this git repo.
