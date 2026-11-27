# Connects to MongoDB - Atlas first, then local MongoDB if Atlas is down.
# Never prints the connection string.

import os
import sys
from pathlib import Path

# Load environment configuration from project root
ROOT_DIR = Path(__file__).resolve().parent.parent
env_path = ROOT_DIR / ".env"

try:
    from dotenv import load_dotenv
    load_dotenv(env_path)
except ImportError:
    pass

import certifi
from pymongo import MongoClient
from pymongo.errors import ConnectionFailure, ServerSelectionTimeoutError

# Used only when neither MONGO_URI nor MONGO_URI_FALLBACK is configured
DEFAULT_LOCAL_URI = "mongodb://127.0.0.1:27017/earthscape"

# Values containing these markers are treated as "not configured yet"
PLACEHOLDER_MARKERS = (
    "<",
    "your_",
    "your-",
    "yourcluster",
    "placehold",
    "changeme",
    "replace_me",
    "example.com",
    "cluster0.abcde.mongodb.net",
)

_mongo_client = None
_db_instance = None
_active_mode = None


def is_placeholder_uri(uri: str) -> bool:
    """True when a connection string is empty or still an .env.example placeholder."""
    if not uri:
        return True
    low = uri.lower()
    return any(marker in low for marker in PLACEHOLDER_MARKERS)


def _is_tls_uri(uri: str) -> bool:
    """Atlas (mongodb+srv) and explicit tls/ssl URIs need a CA bundle on Windows."""
    low = uri.lower()
    return "mongodb+srv" in low or "tls=true" in low or "ssl=true" in low


def _build_client(uri: str, timeout_ms: int) -> MongoClient:
    kwargs = {
        "serverSelectionTimeoutMS": timeout_ms,
        "connectTimeoutMS": timeout_ms,
        "socketTimeoutMS": timeout_ms,
        "maxPoolSize": 50,
    }
    if _is_tls_uri(uri):
        kwargs["tlsCAFile"] = certifi.where()
    return MongoClient(uri, **kwargs)


def get_active_mode():
    """'primary' (Atlas), 'fallback' (local), 'default' or 'unreachable'."""
    return _active_mode


def get_mongo_client():
    """Return the connection in use, choosing primary or fallback once per process."""
    global _mongo_client, _active_mode

    if _mongo_client is not None:
        return _mongo_client

    primary = (os.getenv("MONGO_URI") or "").strip()
    fallback = (os.getenv("MONGO_URI_FALLBACK") or "").strip()

    candidates = []
    if not is_placeholder_uri(primary):
        candidates.append(("primary", primary))
    if not is_placeholder_uri(fallback):
        candidates.append(("fallback", fallback))
    if not candidates:
        # Nothing configured: behave as before and let the local server answer.
        candidates.append(("default", DEFAULT_LOCAL_URI))

    last_client = None
    for label, uri in candidates:
        # Primary gets a short probe so an offline/blocked network fails over quickly.
        # Building the client is inside the try: an SRV/DNS lookup failure raises
        # ConfigurationError there, before any ping can be attempted.
        client = None
        try:
            client = _build_client(uri, 3000 if label == "primary" else 6000)
            last_client = client
            client.admin.command("ping")
        except (ConnectionFailure, ServerSelectionTimeoutError) as exc:
            print(
                f"[db] {label} database unreachable ({type(exc).__name__}); "
                f"trying next option...",
                file=sys.stderr,
            )
            if client is not None:
                try:
                    client.close()
                except Exception:
                    pass
            continue
        except Exception as exc:
            print(
                f"[db] {label} database error ({type(exc).__name__}); trying next option...",
                file=sys.stderr,
            )
            if client is not None:
                try:
                    client.close()
                except Exception:
                    pass
            continue

        _mongo_client = client
        _active_mode = label
        kind = "Atlas/TLS" if _is_tls_uri(uri) else "local MongoDB"
        print(f"[db] Connected using {label} database ({kind}).", file=sys.stderr)
        return _mongo_client

    # Nothing answered: hand back a client anyway so routes fail with the normal
    # HTTP 503 "Database service unavailable" instead of crashing at import time.
    print(
        "[db] WARNING: no database reachable (primary and fallback both failed). "
        "API calls will return HTTP 503 until one is available.",
        file=sys.stderr,
    )
    if last_client is None:
        # Nothing could even be constructed (e.g. DNS failure); hand back a lazily
        # connecting local client so routes still fail with HTTP 503, not a crash.
        last_client = _build_client(DEFAULT_LOCAL_URI, 6000)
    _mongo_client = last_client
    _active_mode = "unreachable"
    return _mongo_client


def get_db():
    global _db_instance
    if _db_instance is None:
        client = get_mongo_client()
        db_name = os.getenv("DB_NAME", "earthscape")
        _db_instance = client[db_name]
    return _db_instance


def get_collection(name: str):
    """Returns a specific MongoDB collection."""
    db = get_db()
    return db[name]

# Helper aliases for standard collections
def users_col(): return get_collection("users")
def climate_readings_col(): return get_collection("climate_readings")
def live_readings_col(): return get_collection("live_readings")
def aggregates_col(): return get_collection("aggregates")
def anomalies_col(): return get_collection("anomalies")
def predictions_col(): return get_collection("predictions")
def correlations_col(): return get_collection("correlations")
def alerts_col(): return get_collection("alerts")
def settings_col(): return get_collection("settings")
def feedback_col(): return get_collection("feedback")
def job_logs_col(): return get_collection("job_logs")
