REVOKE UPDATE ON users FROM app_rw, worker_rw;
GRANT UPDATE (reserved) ON users TO app_rw;
GRANT UPDATE (balance, reserved) ON users TO worker_rw;
