#!/bin/sh
set -e
psql -v ON_ERROR_STOP=1 -U postgres -d studio <<SQL
CREATE ROLE app_rw LOGIN PASSWORD '$APP_DB_PASSWORD';
CREATE ROLE worker_rw LOGIN PASSWORD '$WORKER_DB_PASSWORD';
GRANT SELECT, UPDATE ON users TO app_rw, worker_rw;
GRANT SELECT, INSERT, UPDATE ON jobs TO app_rw, worker_rw;
GRANT SELECT, INSERT ON ledger TO app_rw, worker_rw;
GRANT USAGE ON ALL SEQUENCES IN SCHEMA public TO app_rw, worker_rw;
ALTER TABLE jobs ENABLE ROW LEVEL SECURITY;
ALTER TABLE ledger ENABLE ROW LEVEL SECURITY;
CREATE POLICY own_jobs ON jobs TO app_rw
  USING (user_id = NULLIF(current_setting('app.user_id', true), '')::int);
CREATE POLICY own_ledger ON ledger TO app_rw
  USING (user_id = NULLIF(current_setting('app.user_id', true), '')::int);
CREATE POLICY worker_jobs ON jobs TO worker_rw USING (true);
CREATE POLICY worker_ledger ON ledger TO worker_rw USING (true);
SQL
