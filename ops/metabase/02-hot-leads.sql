-- Metabase native query (database: Quickly, read-only login analytics_ro).
-- [[ ... {{since}} ... ]] is an optional Metabase variable: add it as type "Date", label "Sent since".
SELECT r.replied_at AS "Replied (UTC)", l.custom_data->>'company' AS "Brand", l.email AS "Email",
  l.custom_data->>'first_name' AS "First name", l.custom_data->>'niche' AS "Niche",
  l.custom_data->>'country' AS "Country", l.custom_data->>'track' AS "Track", c.name AS "Campaign"
FROM campaign_lead cl
JOIN lead l ON l.id = cl.lead_id
JOIN campaign c ON c.id = cl.campaign_id
CROSS JOIN LATERAL (SELECT MAX(replied_at) AS replied_at FROM lead_reply r
                    WHERE r.lead_id = cl.lead_id AND r.campaign_id = cl.campaign_id) r
WHERE cl.interest_status = 'interested'
ORDER BY r.replied_at DESC NULLS LAST
