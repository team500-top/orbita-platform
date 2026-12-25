CREATE TABLE IF NOT EXISTS users (
  id BIGSERIAL PRIMARY KEY,
  telegram_id BIGINT UNIQUE,
  name TEXT NOT NULL DEFAULT '',
  stage TEXT NOT NULL DEFAULT 'open',
  niche TEXT NOT NULL DEFAULT '',
  channel TEXT NOT NULL DEFAULT 'organic',
  created_at TIMESTAMPTZ NOT NULL DEFAULT now()
);
CREATE TABLE IF NOT EXISTS events (
  id BIGSERIAL PRIMARY KEY,
  user_id BIGINT REFERENCES users(id),
  kind TEXT NOT NULL,
  payload JSONB NOT NULL DEFAULT '{}'::jsonb,
  created_at TIMESTAMPTZ NOT NULL DEFAULT now()
);
CREATE TABLE IF NOT EXISTS projects (
  id BIGSERIAL PRIMARY KEY,
  owner_id BIGINT REFERENCES users(id),
  name TEXT NOT NULL,
  slug TEXT UNIQUE NOT NULL,
  stage TEXT NOT NULL DEFAULT 'idea',
  revenue_month_usd NUMERIC(12,2) NOT NULL DEFAULT 0,
  public_metrics JSONB NOT NULL DEFAULT '{}'::jsonb,
  private_metrics JSONB NOT NULL DEFAULT '{}'::jsonb,
  pitch_deck_url TEXT NOT NULL DEFAULT '',
  created_at TIMESTAMPTZ NOT NULL DEFAULT now()
);
CREATE TABLE IF NOT EXISTS club_members (
  id BIGSERIAL PRIMARY KEY,
  user_id BIGINT UNIQUE REFERENCES users(id),
  tariff TEXT NOT NULL DEFAULT 'club_50',
  small_group TEXT NOT NULL DEFAULT '',
  onboarding_step INT NOT NULL DEFAULT 0,
  active BOOLEAN NOT NULL DEFAULT true,
  joined_at TIMESTAMPTZ NOT NULL DEFAULT now()
);
CREATE TABLE IF NOT EXISTS tracking_leads (
  id BIGSERIAL PRIMARY KEY,
  user_id BIGINT REFERENCES users(id),
  project_id BIGINT REFERENCES projects(id),
  free_sessions_done INT NOT NULL DEFAULT 0,
  publication_consent BOOLEAN NOT NULL DEFAULT false,
  tariff TEXT NOT NULL DEFAULT '',
  status TEXT NOT NULL DEFAULT 'diagnostic',
  created_at TIMESTAMPTZ NOT NULL DEFAULT now()
);
CREATE TABLE IF NOT EXISTS pitches (
  id BIGSERIAL PRIMARY KEY,
  project_id BIGINT REFERENCES projects(id),
  session_date DATE NOT NULL,
  venue TEXT NOT NULL DEFAULT '',
  score NUMERIC(5,2),
  feedback TEXT NOT NULL DEFAULT '',
  created_at TIMESTAMPTZ NOT NULL DEFAULT now()
);
CREATE TABLE IF NOT EXISTS publications (
  id BIGSERIAL PRIMARY KEY,
  publish_date DATE NOT NULL,
  publish_time TEXT NOT NULL,
  resource TEXT NOT NULL,
  format TEXT NOT NULL,
  topic TEXT NOT NULL,
  service TEXT NOT NULL,
  model TEXT NOT NULL DEFAULT 'FREE',
  kpi TEXT NOT NULL DEFAULT '',
  status TEXT NOT NULL DEFAULT 'queued',
  created_at TIMESTAMPTZ NOT NULL DEFAULT now()
);
CREATE INDEX IF NOT EXISTS idx_pub_date ON publications(publish_date, status);
CREATE TABLE IF NOT EXISTS service_runs (
  id BIGSERIAL PRIMARY KEY,
  service_id TEXT NOT NULL,
  status TEXT NOT NULL,
  duration_ms INT NOT NULL DEFAULT 0,
  detail TEXT NOT NULL DEFAULT '',
  created_at TIMESTAMPTZ NOT NULL DEFAULT now()
);
CREATE TABLE IF NOT EXISTS okr_metrics (
  id BIGSERIAL PRIMARY KEY,
  objective TEXT NOT NULL,
  kr_id TEXT NOT NULL,
  period TEXT NOT NULL,
  target NUMERIC(14,2) NOT NULL,
  actual NUMERIC(14,2) NOT NULL DEFAULT 0,
  alert_threshold TEXT NOT NULL DEFAULT '',
  service TEXT NOT NULL DEFAULT ''
);
CREATE TABLE IF NOT EXISTS finance_snapshots (
  id BIGSERIAL PRIMARY KEY,
  period TEXT NOT NULL,
  revenue_usd NUMERIC(14,2) NOT NULL DEFAULT 0,
  cogs_usd NUMERIC(14,2) NOT NULL DEFAULT 0,
  opex_rub NUMERIC(14,2) NOT NULL DEFAULT 50000,
  ebitda_usd NUMERIC(14,2) NOT NULL DEFAULT 0,
  club_members INT NOT NULL DEFAULT 0,
  tracking_clients INT NOT NULL DEFAULT 0
);

CREATE UNIQUE INDEX IF NOT EXISTS idx_pub_unique ON publications(publish_date,publish_time,resource,topic);

CREATE UNIQUE INDEX IF NOT EXISTS idx_okr_uniq ON okr_metrics(objective,kr_id,period);
CREATE UNIQUE INDEX IF NOT EXISTS idx_fin_uniq ON finance_snapshots(period);
