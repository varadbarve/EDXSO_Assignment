import os

from argon2 import PasswordHasher

hasher = PasswordHasher()
for name, role, balance in [("alice", "user", 100), ("bob", "user", 100),
                            ("admin", "admin", 100), ("probe", "user", 1000000)]:
    digest = hasher.hash(os.environ["SEED_PASSWORD"])
    print(f"INSERT INTO users (email, password_hash, role, balance) VALUES "
          f"('{name}@example.test', '{digest}', '{role}', {balance}) ON CONFLICT (email) DO NOTHING;")
