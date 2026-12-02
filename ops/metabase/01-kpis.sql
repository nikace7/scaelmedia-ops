-- Metabase native query (database: Quickly, read-only login analytics_ro).
-- [[ ... {{since}} ... ]] is an optional Metabase variable: add it as type "Date", label "Sent since".
-- The dashboard has one number card per column below: rates on the top row, the counts behind them
-- (Emails sent, Leads replied, Positive replies, Bounced) on the row under it.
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
SELECT COUNT(*) AS "Leads contacted", SUM(sent) AS "Emails sent",
  COUNT(*) FILTER (WHERE replied) AS "Leads replied",
  COUNT(*) FILTER (WHERE interest_status = 'interested') AS "Positive replies",
  COUNT(*) FILTER (WHERE enrollment_status = 'bounced') AS "Bounced",
  ROUND(100.0 * COUNT(*) FILTER (WHERE replied) / NULLIF(COUNT(*), 0), 1) AS "Reply %",
  ROUND(100.0 * COUNT(*) FILTER (WHERE interest_status = 'interested') / NULLIF(COUNT(*), 0), 1) AS "Positive %",
  ROUND(100.0 * COUNT(*) FILTER (WHERE enrollment_status = 'bounced') / NULLIF(COUNT(*), 0), 1) AS "Bounce %"
FROM o
