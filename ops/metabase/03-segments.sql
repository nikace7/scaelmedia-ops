-- Metabase native query (database: Quickly, read-only login analytics_ro).
-- [[ ... {{since}} ... ]] is an optional Metabase variable: add it as type "Date", label "Sent since".
WITH contacted AS (
  SELECT cl.id, cl.campaign_id, cl.lead_id, cl.enrollment_status, cl.interest_status, COUNT(e.id) AS sent
  FROM campaign_lead cl
  JOIN email_log e ON e.lead_id = cl.lead_id AND e.campaign_id = cl.campaign_id
  WHERE e.sent_at IS NOT NULL [[AND e.sent_at >= {{since}}]]
  GROUP BY cl.id
),
o AS (
  SELECT c.*, l.custom_data AS cd, cp.name AS campaign,
    EXISTS (SELECT 1 FROM lead_reply r WHERE r.lead_id = c.lead_id AND r.campaign_id = c.campaign_id) AS replied
  FROM contacted c JOIN lead l ON l.id = c.lead_id JOIN campaign cp ON cp.id = c.campaign_id
)
SELECT v.dim AS "Segment", COALESCE(v.val, '(blank)') AS "Value",
  COUNT(*) AS "Leads", SUM(o.sent) AS "Emails",
  COUNT(*) FILTER (WHERE o.replied) AS "Replied",
  ROUND(100.0 * COUNT(*) FILTER (WHERE o.replied) / COUNT(*), 1) AS "Reply %",
  COUNT(*) FILTER (WHERE o.interest_status = 'interested') AS "Positive",
  ROUND(100.0 * COUNT(*) FILTER (WHERE o.interest_status = 'interested') / COUNT(*), 1) AS "Positive %",
  ROUND(100.0 * COUNT(*) FILTER (WHERE o.interest_status = 'interested') / NULLIF(COUNT(*) FILTER (WHERE o.replied), 0), 1) AS "Positive of replies %",
  ROUND(100.0 * COUNT(*) FILTER (WHERE o.enrollment_status = 'bounced') / COUNT(*), 1) AS "Bounce %",
  COUNT(*) FILTER (WHERE o.enrollment_status = 'unsubscribed') AS "Unsubscribed"
FROM o
CROSS JOIN LATERAL (VALUES
  ('1 Niche', o.cd->>'niche'), ('2 Country', o.cd->>'country'), ('3 Track', o.cd->>'track'),
  ('4 Send window', o.cd->>'tz_bucket'), ('5 Compliance tier', o.cd->>'compliance_tier'), ('6 Campaign', o.campaign)
) AS v(dim, val)
GROUP BY v.dim, v.val
ORDER BY v.dim, "Positive %" DESC, "Reply %" DESC
