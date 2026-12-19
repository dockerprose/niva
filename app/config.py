"""Configuration. Niva owns auth, DB and storage.

Secrets: from env if set; otherwise generated once and persisted in the
data directory (0600) so first run works without a known/default secret.
Placeholder values are refused in production.
"""
import os, secrets, json
from pathlib import Path

PLACEHOLDERS={"","change-me","dev-secret-change-me","<redacted>","replace-me"}

def data_dir():
    p=Path(os.environ.get("NIVA_DATA_DIR","data")).expanduser()
    p.mkdir(parents=True,exist_ok=True)
    return p

def _persisted_secret(name):
    f=data_dir()/".secrets.json"
    store={}
    if f.exists():
        try: store=json.loads(f.read_text())
        except Exception: store={}
    if name not in store:
        store[name]=secrets.token_urlsafe(48)
        f.write_text(json.dumps(store))
        try: f.chmod(0o600)
        except OSError: pass
    return store[name]

def secret(env_name, store_name):
    v=os.environ.get(env_name,"").strip()
    if v and v not in PLACEHOLDERS and not v.startswith("change-me"):
        return v
    if os.environ.get("NIVA_ENV")=="production" and v:
        raise RuntimeError(f"{env_name} is a placeholder; set a real secret")
    return _persisted_secret(store_name)

def jwt_secret(): return secret("NIVA_JWT_SECRET","jwt")
def encryption_secret(): return secret("NIVA_KEY_ENCRYPTION_SECRET","key_encryption")
def db_path():
    return os.environ.get("NIVA_DB_PATH") or str(data_dir()/"niva.db")
def cors_origins():
    raw=os.environ.get("NIVA_CORS_ORIGINS","http://localhost:3000,http://127.0.0.1:3000")
    return [o.strip() for o in raw.split(",") if o.strip() and o.strip()!="*"]
def frontend_url(): return os.environ.get("NIVA_FRONTEND_URL","http://localhost:3000").rstrip("/")
def max_upload_bytes(): return int(os.environ.get("NIVA_MAX_UPLOAD_MB","25"))*1024*1024
def max_pages(): return int(os.environ.get("NIVA_MAX_PAGES","250"))
