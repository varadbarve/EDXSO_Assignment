DROP POLICY IF EXISTS admin_read_jobs ON jobs;
CREATE POLICY admin_read_jobs ON jobs FOR SELECT TO app_rw
  USING (current_setting('app.role', true) = 'admin');
