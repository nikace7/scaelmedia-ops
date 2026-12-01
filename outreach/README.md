# Outreach

| File | Public? | What |
|---|---|---|
| [icp-and-angles.md](icp-and-angles.md) | yes | Ideal customer profile and pain points / Klaviyo hooks by niche |
| `private/outreach/offer-and-pricing.md` | **no** | Plans, prices, contract term |
| `private/outreach/sequences/track-a-founder-direct.md` | **no** | 4-step sequence to founders' work emails |
| `private/outreach/sequences/track-b-general-inbox.md` | **no** | 4-step sequence to `info@`/`hello@` asking to route to the founder |
| `private/outreach/reply-playbooks.md` | **no** | Responses for Interested, Pricing, Referral, Not Now, Unsubscribe, OOO, Complaint |

The live email copy, reply scripts and pricing are kept out of this public repo, because prospects could otherwise search the exact wording. They sit in the git-ignored `private/` folder, which has its own private repository.

## Rules every sequence follows
These are checked before a sequence goes into Quickly (see [ops/prelaunch-gate.md](../ops/prelaunch-gate.md)):

- Plain text, under 125 words per email, no images or attachments.
- No links in any step; the offer (a free 3-minute flow teardown) is sent only after a reply.
- An opt-out line in every email ("reply 'no'"), plus sender name, company and postal address.
- Alternates are entered as Quickly **variants**, never as `{a|b}` spintax, which Quickly would send literally.
- Variables come from the CSV columns `scripts/prep_leads.py` writes: `{{greeting}}`, `{{company}}`, `{{founder_ref}}`, `{{niche_hook}}`.
- Track B (shared inbox) openly asks to be forwarded to the founder rather than pretending to be personal.
- Steps 2–4 are replies in the same thread, 3–7 days apart.
