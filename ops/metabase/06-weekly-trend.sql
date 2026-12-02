-- Metabase native query (database: Quickly, read-only login analytics_ro).
-- [[ ... {{since}} ... ]] is an optional Metabase variable: add it as type "Date", label "Sent since".
-- Display: bar chart, x-axis "Week of".
WITH s AS (
  SELECT date_trunc('week', sent_at)::date AS wk, COUNT(*) AS sent
  FROM email_log WHERE sent_at IS NOT NULL [[AND sent_at >= {{since}}]] GROUP BY 1
),
r AS (
  SELECT date_trunc('week', r.replied_at)::date AS wk, COUNT(DISTINCT (r.lead_id, r.campaign_id)) AS replies,
    COUNT(DISTINCT (r.lead_id, r.campaign_id)) FILTER (WHERE cl.interest_status = 'interested') AS positive
  FROM lead_reply r JOIN campaign_lead cl ON cl.lead_id = r.lead_id AND cl.campaign_id = r.campaign_id
  WHERE TRUE [[AND r.replied_at >= {{since}}]]
  GROUP BY 1
)
SELECT to_char(wk, 'YYYY-MM-DD') AS "Week of", COALESCE(s.sent, 0) AS "Emails sent", COALESCE(r.replies, 0) AS "Replies",
  COALESCE(r.positive, 0) AS "Positive replies"
FROM s FULL JOIN r USING (wk)
ORDER BY 1
