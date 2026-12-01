# Retention Audit Checklist

## Part 1 — Free mini teardown (pre-sale, outside-in, ≤ 3-minute video)

Everything here is observable without account access. Use a dedicated seed inbox (e.g. a Gmail used only for teardowns), never your outreach mailboxes.

**Day 0 (prep, 20 min)**
- [ ] Visit the store on mobile **and** desktop. Note pop-up timing, offer, fields (email only? email + SMS?), design, and whether it's annoying.
- [ ] Subscribe with the seed address. Note: double opt-in? SMS consent step? Thank-you message?
- [ ] Add a product to cart, start checkout with the seed address, leave. (Triggers cart/checkout abandonment.)
- [ ] Browse 2–3 product pages while subscribed and logged in via the email link. (Triggers browse abandonment if they have it.)

**Day 2–3 (review, 20 min)** — record what arrived:
- [ ] Welcome: how many emails so far? Does the first deliver the promised offer immediately? Brand story/social proof/best sellers?
- [ ] Abandoned checkout/cart: arrived? timing? reassurance (returns, sizing, shipping) or just a discount?
- [ ] Browse abandonment: present at all?
- [ ] Campaigns: how often? same message to everyone? mostly discounts?
- [ ] Deliverability signals: landed in Gmail Primary/Promotions/Spam? From name consistent? Sending domain authenticated (Gmail "Show original" → SPF/DKIM/DMARC PASS)?
- [ ] Mobile rendering, dark mode, load time of images, unsubscribe link working.

**Video structure (≤ 3 min)**
1. 15s: who you are, what you looked at.
2. 2 min: the 2–3 biggest gaps, each with the fix (e.g. "Your welcome flow is a single email — here's the 4-email structure we'd use").
3. 30s: "This is what we do full-time; happy to walk through implementation on a 20-minute call."

Never claim to have seen their revenue or Klaviyo data. Only comment on what a shopper sees.

---

## Part 2 — Full paid audit (week 1–2 of engagement, with access)

### A. Account & data foundations
- [ ] Shopify ↔ Klaviyo integration healthy; events flowing (Viewed Product, Added to Cart, Started Checkout, Placed Order, Fulfilled Order)
- [ ] Onsite tracking (Active on Site) installed; identification working
- [ ] Catalog sync working (images, prices, categories)
- [ ] Consent: email vs SMS consent captured separately and correctly; SMS compliance per country
- [ ] Profile properties useful for segmentation (gender/category interest, first purchase date, predicted next order)
- [ ] Attribution window setting noted (affects every revenue number — agree it with the client up front)

### B. Deliverability
- [ ] Dedicated sending domain configured (not shared Klaviyo domain), SPF/DKIM aligned, DMARC record with `rua`
- [ ] Google Postmaster Tools domain reputation; Klaviyo deliverability score
- [ ] Bounce rate < 1%, spam complaints < 0.1% (Gmail/Yahoo bulk sender thresholds: keep well under 0.3%)
- [ ] One-click unsubscribe header present (Klaviyo default)
- [ ] Engagement-based sending: campaigns go to engaged segments (e.g. opened/clicked 60/90/120 days) not "everyone"
- [ ] Sunset flow exists; suppressed profiles cleaned
- [ ] Inbox placement seed test (Gmail, Outlook, Yahoo, Apple)

### C. Flows (compare to [core-flows-blueprint.md](core-flows-blueprint.md))
For each flow: exists? live? trigger + filters correct? number of messages, timing, content quality, revenue per recipient (RPR), conversion rate, last edited date.
- [ ] Welcome series (email + SMS)
- [ ] Abandoned checkout · Abandoned cart · Browse abandonment
- [ ] Post-purchase (first-time vs repeat split)
- [ ] Replenishment / reorder (F&B, supplements)
- [ ] Back-in-stock / low inventory (apparel)
- [ ] Winback · Sunset
- [ ] Review/UGC request · VIP/loyalty · Birthday/anniversary
- [ ] Transactional upsells (if Klaviyo sends shipping notifications)

### D. Campaigns
- [ ] Last 90 days: sends per month, segments used, open/click (treat opens as directional — Apple MPP inflates them), placed-order rate, RPR, unsubscribe rate
- [ ] Discount dependency: % of campaigns that are offers
- [ ] Content mix: product, education, story, UGC, launches
- [ ] Testing history: anything tested? documented?
- [ ] SMS campaigns: frequency, opt-out rate, revenue

### E. List growth
- [ ] Pop-up/flyout: conversion rate (target 3–5%+ depending on traffic), offer, timing, mobile UX, teaser, exit intent
- [ ] Two-step email → SMS capture
- [ ] Other sources: checkout opt-in, footer, quiz, landing pages
- [ ] List growth rate vs. churn (unsubs + suppressions) per month

### F. Economics (CAC:LTV baseline — from Shopify + client's ad data)
- [ ] Email/SMS share of total revenue (Klaviyo attributed vs. Shopify total)
- [ ] Repeat purchase rate; time between 1st and 2nd order
- [ ] AOV first vs repeat
- [ ] Cohort LTV at 30/60/90/180/365 days by first-order month
- [ ] Blended CAC (ad spend ÷ new customers) and CAC:LTV ratio
- [ ] Note data quality caveats

### Output
A 1-page summary (top 5 opportunities ranked by revenue impact × effort) + full findings doc + 90-day roadmap. Present on the first strategy call.
