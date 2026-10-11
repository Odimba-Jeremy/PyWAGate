import os
from pathlib import Path

# Paths
BASE_DIR = Path(__file__).resolve().parent

# Auto-load .env file if present
def _load_env():
    for path in [BASE_DIR / ".env"]:
        if path.exists():
            try:
                for line in path.read_text(encoding="utf-8").splitlines():
                    line = line.strip()
                    if line and not line.startswith("#") and "=" in line:
                        k, v = line.split("=", 1)
                        k = k.strip()
                        v = v.strip().strip("'\"")
                        if k and k not in os.environ:
                            os.environ[k] = v
            except Exception:
                pass
            break

_load_env()

DATA_DIR = Path(os.getenv("OPENWA_DATA_DIR", BASE_DIR / "data"))
DATA_DIR.mkdir(parents=True, exist_ok=True)

# Database: Neon / Cloud PostgreSQL (if DATABASE_URL is set), otherwise SQLite
DATABASE_URL = os.getenv("DATABASE_URL", "")
DB_PATH = str(DATA_DIR / os.getenv("OPENWA_DB_NAME", "openwa.db"))

# Server settings
HOST = os.getenv("OPENWA_HOST", "0.0.0.0")
PORT = int(os.getenv("PORT", os.getenv("OPENWA_PORT", "3000")))
DEBUG = os.getenv("OPENWA_DEBUG", "true").lower() in ("true", "1", "yes")

# Security
API_KEY = os.getenv("OPENWA_API_KEY", "")
ADMIN_PASSWORD = os.getenv("ADMIN_PASSWORD", os.getenv("OPENWA_API_KEY", "admin123"))
WEBHOOK_SECRET = os.getenv("OPENWA_WEBHOOK_SECRET", "openwa-secret-key")

# Sessions directory for WhatsApp credentials
SESSION_DIR = DATA_DIR / "sessions"
SESSION_DIR.mkdir(parents=True, exist_ok=True)
