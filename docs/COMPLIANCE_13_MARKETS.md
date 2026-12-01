# B2B Cold Email Compliance — 13 Target Markets

> **Not legal advice.** This is a practical summary to keep Scaelmedia on the safe side. Laws change; for anything big (a market becoming > 20% of volume, a complaint from a regulator) ask a local lawyer. Last reviewed: December 2026.

## Rules that apply to EVERY email, every market
1. **Honest identity.** Real sender name, "Scaelmedia" named in the signature, honest subject line (no fake "Re:" / "Fwd:").
2. **Postal address in every email.** Required by US CAN-SPAM, Canada CASL, and good practice elsewhere. A virtual mailbox or registered business address is fine. Put it on one line in the signature as plain text.
3. **Easy opt-out in every email.** Our line: *"Not relevant? Reply 'no' and I won't email again."* Honour it **immediately** (legal maximums: 10 business days US/CASL, 5 working days AU/NZ).
4. **Suppression list forever.** Anyone who opts out, complains or says "remove me" is never emailed again from any domain. Quickly's unsubscribe status + a master `do-not-contact` list.
5. **Relevance.** Only email people whose job relates to what we sell (founders, marketing, e-commerce). This is what makes "legitimate interest" and "conspicuous publication" exceptions work.
6. **Record the source.** Keep where/when you found each address (`email_source` column + date). Store raw lists in `leads/` only.
7. **Data minimisation & retention.** Collect only name, role, company, work email, country. Delete non-responders after 12 months.
8. **Answer data requests.** If someone asks "where did you get my data?" or "delete me": reply within 7 days, tell them the source, delete and suppress.
9. **No purchased "consented" lists** pretending to be opt-in. No scraping behind logins.

## Tier summary (what `prep_leads.py` tags)

| Tier | Markets | Plain-English rule |
|---|---|---|
| **T1** opt-out | US | Allowed without prior consent if you follow CAN-SPAM (identity, address, opt-out) |
| **T2** B2B legitimate interest / opt-out | UK, Ireland, Netherlands, Sweden, Norway, UAE | Allowed to *company/role* addresses of incorporated businesses with a relevant offer and an opt-out. **Not** to sole traders/individuals' personal addresses |
| **T3** strict: consent or "conspicuous publication" | Canada, Australia, New Zealand, Singapore, Denmark, Switzerland | Only addresses the business itself published (website contact/team page) with no "no solicitations" notice, and only about their role. Otherwise skip. `needs_review=yes` flags rows not sourced from the website |

## Country by country

| Country | Main law(s) | B2B cold email position | What we do |
|---|---|---|---|
| 🇺🇸 **United States** | CAN-SPAM Act | Opt-out regime. Consent not required for B2B | Postal address + opt-out line; honour within 10 business days (we do same day) |
| 🇨🇦 **Canada** | CASL | Consent required. Exception = *implied consent by conspicuous publication*: address published by them, no "no unsolicited email" statement, message relevant to their role. Big fines | T3. Use website-published addresses only (founder email on About/Contact page or `info@`). Keep a screenshot/URL + date. Identity + postal address + unsubscribe in every email |
| 🇬🇧 **United Kingdom** | UK GDPR + PECR (+ Data (Use and Access) Act 2025 updates) | PECR allows unsolicited email to **corporate subscribers** (Ltd/PLC/LLP) without consent; UK GDPR basis = legitimate interest | Only incorporated companies. Skip sole traders/partnerships. Keep a short Legitimate Interest Assessment (template below). Privacy notice reachable on request |
| 🇮🇪 **Ireland** | GDPR + S.I. 336/2011 (ePrivacy) | Unsolicited email to corporate addresses allowed with opt-out; individuals need consent | Company/role addresses only. Same LIA |
| 🇳🇱 **Netherlands** | GDPR + Telecommunicatiewet art. 11.7 | Consent needed for natural persons incl. sole traders (eenmanszaak); legal entities (BV/NV) may be emailed with opt-out | Only BV/NV brands. Skip eenmanszaak. Same LIA |
| 🇸🇪 **Sweden** | GDPR + Marknadsföringslagen | Consent for natural persons; legal persons (AB) can be emailed with opt-out | Only AB companies. Skip enskild firma |
| 🇩🇰 **Denmark** | GDPR + Markedsføringsloven §10 | Prior consent required for electronic marketing **including to businesses** | T3. Default: don't cold email; use LinkedIn / warm intro first, then email after they engage. If emailing, keep it 1:1, non-promotional question, low volume — your risk call |
| 🇳🇴 **Norway** | Personopplysningsloven (GDPR via EEA) + Markedsføringsloven §15 | Consent for natural persons; emails to companies (incl. an employee's work address in their role) allowed with opt-out | Company addresses only, role-relevant |
| 🇨🇭 **Switzerland** | nFADP (revDSG) + UWG Art. 3(1)(o) | Mass advertising without consent is unfair competition — applies B2B too. Individually written 1:1 emails sit in a grey area | T3. Low volume, genuinely individual first lines, website-published addresses, opt-out always |
| 🇦🇪 **UAE** | PDPL (Federal Decree-Law 45/2021) + TDRA marketing rules | B2B email generally treated as opt-out; data minimisation applies. Work week Mon–Fri | Professional, relevant, opt-out always. Avoid Friday afternoons |
| 🇦🇺 **Australia** | Spam Act 2003 | Consent required; *inferred consent* via conspicuous publication (published, role-relevant, no "no spam" notice). Identify sender + functional unsubscribe; honour within 5 business days | T3. Website-published addresses only; keep source evidence |
| 🇳🇿 **New Zealand** | Unsolicited Electronic Messages Act 2007 | Consent required; *deemed consent* via conspicuous publication, role-relevant. Unsubscribe honoured within 5 working days | Same as Australia |
| 🇸🇬 **Singapore** | Spam Control Act + PDPA | PDPA largely excludes *business contact information*. Spam Control Act hits *bulk* unsolicited commercial email (≈100+ similar messages in 24h, 1,000 in 30 days, 10,000 in a year): then `<ADV>` in the subject + unsubscribe required | Keep Singapore volume well under the bulk thresholds, or add `<ADV>` to subjects for that campaign. Opt-out always |

## Legitimate Interest Assessment (one paragraph, keep it in this repo)
> **Purpose:** offering Klaviyo email/SMS retention services to e-commerce brands that already use Klaviyo. **Necessity:** a short, relevant email to a decision-maker's business address is the least intrusive way to reach them; no special-category data is used. **Balance:** recipients are business decision-makers acting in their role; the message is relevant to their job; every email has an immediate opt-out; data is limited to name, role, company, business email and country; non-responders are deleted after 12 months; opt-outs are suppressed permanently. **Outcome:** legitimate interest applies for UK/IE/NL/SE/NO incorporated businesses.

## Workflow in practice
1. `prep_leads.py` tags each lead's tier.
2. T1/T2 → normal campaigns. Remove sole traders where you can tell (no Ltd/BV/AB etc., personal-looking store).
3. T3 → only rows with `needs_review=no`, or review by hand. To skip entirely: `--exclude-tier T3`.
4. Denmark → default to not emailing cold.
5. Singapore → stay below bulk thresholds.
