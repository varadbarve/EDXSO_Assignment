#!/usr/bin/env bash
set -euo pipefail
cd "$(dirname "$0")/.."
if [ -e .env ]; then
  echo ".env already exists"
  exit 1
fi
umask 077
while IFS='=' read -r name _ || [ -n "$name" ]; do
  [[ "$name" =~ ^[A-Z_]+$ ]] || continue
  echo "$name=$(openssl rand -hex 24)"
done < .env.example > .env
echo ".env created"
