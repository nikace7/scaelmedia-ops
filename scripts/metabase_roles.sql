-- One-time (safe to re-run) database setup for the Metabase dashboard.
-- Run from the scaelmedia-ops folder; see docs/OPERATOR_GUIDE.md section 4b.
--
--   metabase      owns the "metabase" database (Metabase's own settings and dashboards)
--   analytics_ro  read-only login Metabase uses to read Quickly's data
--
-- analytics_ro gets SELECT on an allowlist of tables only. It cannot read OAuth
-- tokens (gmail_account, office365_account), app settings/API keys (app_setting,
-- api_key), user logins (app_user), mailbox bodies, or the secret columns of inbox.

SELECT format('CREATE ROLE metabase LOGIN PASSWORD %L', :'mb_pass')
WHERE NOT EXISTS (SELECT 1 FROM pg_roles WHERE rolname = 'metabase') \gexec
SELECT format('ALTER ROLE metabase PASSWORD %L', :'mb_pass') \gexec

SELECT format('CREATE ROLE analytics_ro LOGIN PASSWORD %L', :'ro_pass')
WHERE NOT EXISTS (SELECT 1 FROM pg_roles WHERE rolname = 'analytics_ro') \gexec
SELECT format('ALTER ROLE analytics_ro PASSWORD %L', :'ro_pass') \gexec

SELECT 'CREATE DATABASE metabase OWNER metabase'
WHERE NOT EXISTS (SELECT 1 FROM pg_database WHERE datname = 'metabase') \gexec

GRANT CONNECT ON DATABASE quickly TO analytics_ro;
GRANT USAGE ON SCHEMA public TO analytics_ro;
GRANT SELECT ON campaign, campaign_lead, email_log, lead, lead_reply, sequence, sequence_variant
  TO analytics_ro;
GRANT SELECT (id, email, display_name, max_emails_per_day, paused) ON inbox TO analytics_ro;
