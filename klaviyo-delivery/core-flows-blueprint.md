# Core Flows Blueprint — Scaelmedia Standard

Default architecture we build or rebuild for every client. Adapt timing and content to niche (see [outreach/icp-and-angles.md](../outreach/icp-and-angles.md)). Every flow: smart sending ON (except transactional-style), UTM tagging ON, exit when a purchase happens (Placed Order since starting the flow), and a test plan.

Build priority: **Welcome → Abandoned Checkout → Abandoned Cart → Browse → Post-Purchase → Winback → Sunset**, then niche flows.

---

## 1. Welcome Series
**Trigger:** added to newsletter list (pop-up/footer). **Filter:** has not placed order.
**Split:** SMS-consented vs email-only.
| # | Timing | Content |
|---|---|---|
| E1 | Immediately | Deliver the offer/code, brand promise, best sellers |
| SMS1 | +5 min (if SMS consent) | Code + 1 line, link to best sellers |
| E2 | +1 day | Brand story / founder note / why it's different |
| E3 | +2 days | Social proof: reviews, UGC, press |
| E4 | +2 days | Category education (fit guide / how to use / ingredients) |
| E5 | +2 days | Offer reminder — "code expires soon" (only if offer had an expiry) |
| E6 | +3 days | Soft close: bestseller bundle or quiz |
**Test first:** offer type in pop-up (% vs $ vs gift), E1 subject line.

## 2. Abandoned Checkout
**Trigger:** Started Checkout. **Filter:** placed order zero times since starting flow.
| # | Timing | Content |
|---|---|---|
| E1 | +1 h | Dynamic cart block, reassurance (shipping, returns, sizing) |
| SMS1 | +2 h | Short reminder with checkout link |
| E2 | +24 h | Reviews for products in cart, FAQ |
| E3 | +48 h | Offer only for first-time buyers (conditional split on order count) |

## 3. Abandoned Cart (Added to Cart, no checkout)
**Trigger:** Added to Cart. **Filter:** not in Abandoned Checkout in last 24h, no checkout started.
E1 +2 h (cart contents + benefit), E2 +24 h (social proof).

## 4. Browse Abandonment
**Trigger:** Viewed Product. **Filters:** not in cart/checkout flows in last 24h; not received this flow in 14 days.
E1 +2–4 h (viewed product + related), E2 +24 h (reviews / similar items). Optional SMS for high-intent (viewed 3+ times).

## 5. Post-Purchase
**Trigger:** Placed Order. **Split:** first order vs repeat.
| First-time buyer | Repeat buyer |
|---|---|
| E1 +0: thank you, what happens next | E1 +0: VIP thank-you |
| E2 on Fulfilled +3d: how to use/style/take it | E2 +7d: new arrivals / complementary |
| E3 +10d: education / community | E3 +14d: review request |
| E4 +14d: review request | |
| E5 +21d: cross-sell based on category | |

## 6. Winback
**Trigger:** Placed Order, then wait (time delay) and check no new order. Use niche purchase cycle: apparel ~90d, supplements ~45d after expected run-out, F&B ~30–45d.
E1 "we miss you" + new arrivals, E2 +7d incentive, E3 +7d last chance. SMS optional on E2.

## 7. Sunset (protects deliverability)
**Trigger:** segment "subscribed 90+ days ago AND no opens/clicks in 120 days AND no orders in 180 days" (adjust to list size; opens are unreliable due to Apple MPP — weight clicks and site activity).
E1 "Still want to hear from us?" with a click-to-stay link; E2 +5d final notice; then suppress non-clickers.

## Niche flows
| Flow | Niche | Trigger / note |
|---|---|---|
| Replenishment | Supplements, F&B | Placed Order + days until run-out (serving count ÷ daily use − 5 days) |
| Subscription save | Supplements, F&B | Subscription cancellation event (Recharge/Skio integration) |
| Back in Stock | Apparel | Klaviyo back-in-stock subscribe |
| Low inventory / Price drop | Apparel | Catalog-based triggers |
| Size/fit help | Apparel | Browse/cart flows with fit guide block |
| Review / UGC | All | Fulfilled Order + niche-appropriate delay |
| Birthday | All | Date property |
| VIP | All | Segment: 3+ orders or top 10% CLV |

## SMS rules
- Only to SMS-consented profiles; respect quiet hours and country rules (US TCPA/10DLC, CA, UK, AU).
- Max ~4–6 promotional SMS per month; every SMS identifies the brand and has opt-out ("Reply STOP").

## QA before any flow goes live
- [ ] Trigger + filters reviewed by a second pair of eyes
- [ ] Every message previewed with a real profile (dynamic blocks render)
- [ ] Links + UTMs tested; discount codes valid and unique where needed
- [ ] Mobile + dark mode checked
- [ ] Smart sending setting intentional
- [ ] Flow set to **Live** (not Manual) once approved by client
