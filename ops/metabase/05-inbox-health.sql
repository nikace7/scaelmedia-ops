-- Metabase native query (database: Quickly, read-only login analytics_ro).
-- [[ ... {{since}} ... ]] is an optional Metabase variable: add it as type "Date", label "Sent since".
WITH last_send AS (
  SELECT DISTINCT ON (e.campaign_id, e.lead_id) e.campaign_id, e.lead_id, e.inbox_id, e.sent_at
  FROM email_log e WHERE e.sent_at IS NOT NULL
  ORDER BY e.campaign_id, e.lead_id, e.sent_at DESC
),
bounces AS (  -- a bounce is counted on the inbox and day of the last email that lead was sent
  SELECT ls.inbox_id, ls.sent_at::date AS day, COUNT(*) AS bounced
  FROM last_send ls JOIN campaign_lead cl ON cl.campaign_id = ls.campaign_id AND cl.lead_id = ls.lead_id
  WHERE cl.enrollment_status = 'bounced' GROUP BY 1, 2
),
sent AS (
  SELECT e.inbox_id, e.sent_at::date AS day, COUNT(*) AS sent
  FROM email_log e WHERE e.sent_at IS NOT NULL [[AND e.sent_at >= {{since}}]] GROUP BY 1, 2
)
SELECT s.day AS "Day (UTC)", i.email AS "Inbox", s.sent AS "Sent", COALESCE(b.bounced, 0) AS "Bounced",
  ROUND(100.0 * COALESCE(b.bounced, 0) / s.sent, 1) AS "Bounce %",
  CASE WHEN 100.0 * COALESCE(b.bounced, 0) / s.sent > 3 THEN 'PAUSE THIS INBOX' ELSE 'ok' END AS "Status"
FROM sent s JOIN inbox i ON i.id = s.inbox_id
LEFT JOIN bounces b ON b.inbox_id = s.inbox_id AND b.day = s.day
ORDER BY s.day DESC, i.email
