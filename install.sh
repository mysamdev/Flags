#!/usr/bin/env bash
set -euo pipefail
cd "$(dirname "$0")"
umask 077
if [[ ! -f .env ]]; then
python3 - <<'PY'
import hashlib,secrets,getpass,pathlib,os
p=getpass.getpass('Set superadmin password (minimum 16 characters): ')
if len(p)<16:raise SystemExit('Password too short')
salt=secrets.token_bytes(16)
h=hashlib.scrypt(p.encode(),salt=salt,n=16384,r=8,p=1)
pathlib.Path('.env').write_text('FLAGS_ADMIN_HASH='+salt.hex()+':'+h.hex()+'\n')
os.chmod('.env',0o600)
PY
fi
docker compose up -d --build
