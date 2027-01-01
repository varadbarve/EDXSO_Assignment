CREATE TABLE users (
  id serial PRIMARY KEY,
  email text UNIQUE NOT NULL,
  password_hash text NOT NULL,
  role text NOT NULL DEFAULT 'user',
  balance int NOT NULL DEFAULT 100 CHECK (balance >= 0),
  reserved int NOT NULL DEFAULT 0 CHECK (reserved >= 0 AND reserved <= balance)
);
CREATE TABLE jobs (
  id uuid PRIMARY KEY DEFAULT gen_random_uuid(),
  user_id int NOT NULL REFERENCES users(id),
  status text NOT NULL DEFAULT 'queued',
  cost int NOT NULL DEFAULT 10,
  idempotency_key text NOT NULL,
  created_at timestamptz DEFAULT now(),
  started_at timestamptz,
  UNIQUE (user_id, idempotency_key)
);
CREATE TABLE ledger (
  id serial PRIMARY KEY,
  job_id uuid NOT NULL REFERENCES jobs(id),
  user_id int NOT NULL,
  kind text NOT NULL,
  amount int NOT NULL,
  created_at timestamptz DEFAULT now(),
  UNIQUE (job_id, kind)
);
