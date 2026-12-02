-- Metabase native query (database: Quickly, read-only login analytics_ro).
-- [[ ... {{since}} ... ]] is an optional Metabase variable: add it as type "Date", label "Sent since".
WITH sends AS (
  SELECT e.campaign_id, e.lead_id, e.sequence_index, e.variant_id, e.sent_at
  FROM email_log e WHERE e.sent_at IS NOT NULL [[AND e.sent_at >= {{since}}]]
),
first_reply AS (
  SELECT lead_id, campaign_id, MIN(replied_at) AS replied_at FROM lead_reply GROUP BY lead_id, campaign_id
),
credited AS (  -- each reply is credited to the last email the lead got before replying
  SELECT DISTINCT ON (s.campaign_id, s.lead_id) s.campaign_id, s.lead_id, s.sequence_index, s.variant_id
  FROM sends s JOIN first_reply r ON r.lead_id = s.lead_id AND r.campaign_id = s.campaign_id AND s.sent_at <= r.replied_at
  ORDER BY s.campaign_id, s.lead_id, s.sent_at DESC
)
SELECT c.name AS "Campaign", s.sequence_index + 1 AS "Step", COALESCE(v.label, 'Main') AS "Variant",
  COUNT(*) AS "Emails sent", COUNT(cr.lead_id) AS "Replies",
  ROUND(100.0 * COUNT(cr.lead_id) / COUNT(*), 1) AS "Reply %",
  COUNT(cr.lead_id) FILTER (WHERE cl.interest_status = 'interested') AS "Positive"
FROM sends s
JOIN campaign c ON c.id = s.campaign_id
LEFT JOIN sequence_variant v ON v.id = s.variant_id
LEFT JOIN credited cr ON cr.campaign_id = s.campaign_id AND cr.lead_id = s.lead_id
  AND cr.sequence_index = s.sequence_index AND cr.variant_id IS NOT DISTINCT FROM s.variant_id
LEFT JOIN campaign_lead cl ON cl.campaign_id = s.campaign_id AND cl.lead_id = s.lead_id
GROUP BY c.name, s.sequence_index, COALESCE(v.label, 'Main')
ORDER BY 1, 2, 3
