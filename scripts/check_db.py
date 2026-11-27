# Diagnoses MongoDB Atlas or local MongoDB connection health. Provides clear, actionable
# guidance if IP whitelist, network, or authentication fails.

import os
import sys
from pathlib import Path

# Load .env from project root
ROOT_DIR = Path(__file__).resolve().parent.parent
env_file = ROOT_DIR / ".env"

try:
    from dotenv import load_dotenv
    load_dotenv(env_file)
except ImportError:
    pass

import certifi
from pymongo import MongoClient
from pymongo.errors import (
    ConfigurationError,
    OperationFailure,
    ServerSelectionTimeoutError,
    PyMongoError
)

def test_connection():
    mongo_uri = os.getenv("MONGO_URI")
    db_name = os.getenv("DB_NAME", "earthscape")

    print(" EarthScape Climate Agency - Database Connection Diagnostic")

    if not mongo_uri or "cluster0.abcde.mongodb.net" in mongo_uri or "<" in mongo_uri:
        print("[!] NOTICE: MONGO_URI is currently set to a placeholder in .env:")
        print("    " + (mongo_uri if mongo_uri else "None"))
        print("\nTo connect to your MongoDB Atlas Free M0 cluster:")
        print(" 1. Log into https://cloud.mongodb.com")
        print(" 2. Under 'Network Access', ensure your IP is added (or 0.0.0.0/0 for anywhere)")
        print(" 3. Under 'Database Access', create a user with readWriteAnyDatabase permission")
        print(" 4. Click 'Connect' -> 'Drivers' -> 'Python' to copy your connection string")
        print(" 5. Update MONGO_URI inside earthscape-eproject/.env\n")
        print("Note: If testing offline or without Atlas, you can point MONGO_URI to a local MongoDB:")
        print("    MONGO_URI=mongodb://localhost:27017/earthscape")
        return False

    # Strictly protect credentials: print only cluster host
    cluster_host = "MongoDB Server"
    if "@" in mongo_uri:
        cluster_host = mongo_uri.split("@")[-1].split("/")[0]
    elif "://" in mongo_uri:
        cluster_host = mongo_uri.split("://")[-1].split("/")[0]

    is_tls = (
        "mongodb+srv" in mongo_uri
        or "tls=true" in mongo_uri.lower()
        or "ssl=true" in mongo_uri.lower()
    )
    scheme = "mongodb+srv" if "mongodb+srv" in mongo_uri else "mongodb"
    print(f"[*] Testing connection to: {scheme}://*****:*****@{cluster_host}")
    print(f"[*] Target database: {db_name}")
    print(f"[*] Initiating {'TLS ' if is_tls else ''}ping (timeout = 8 seconds)...")

    try:
        connect_kwargs = {
            "serverSelectionTimeoutMS": 8000,
            "connectTimeoutMS": 8000,
            "socketTimeoutMS": 8000,
        }
        # Atlas / TLS connections need certifi for reliable Windows handshakes.
        # A local mongodb://127.0.0.1 server is not TLS-enabled unless asked.
        if is_tls:
            connect_kwargs["tlsCAFile"] = certifi.where()
        client = MongoClient(mongo_uri, **connect_kwargs)
        
        # Issue an admin ping command to verify round-trip network connectivity
        response = client.admin.command('ping')
        
        db = client[db_name]
        collections = db.list_collection_names()

        print("\n[+] SUCCESS! Successfully connected to MongoDB.")
        print(f"    - Ping Response: {response}")
        print(f"    - Existing Collections in '{db_name}': {collections if collections else '(None yet - will be initialized)'}")
        client.close()
        return True

    except OperationFailure as op_err:
        if "auth" in str(op_err).lower() or op_err.code in [18, 8000]:
            print("\n[X] AUTHENTICATION FAILED:")
            print(f"    Reason: {op_err.details if hasattr(op_err, 'details') else op_err}")
            print("\nFix:")
            print(" 1. Check the username and password inside your MONGO_URI string in .env.")
            print(" 2. Ensure special characters in passwords are URL-encoded (e.g. '@' becomes '%40').")
        else:
            print(f"\n[X] MONGODB OPERATION ERROR: {op_err}")
        return False

    except ServerSelectionTimeoutError as timeout_err:
        print("\n[X] CONNECTION TIMED OUT (ServerSelectionTimeoutError):")
        print(f"    Details: {timeout_err}")
        print("\nMost Common Causes & Solutions:")
        print(" 1. IP Whitelist: Atlas blocked your IP address.")
        print("    -> Go to MongoDB Atlas -> Security -> Network Access -> Click 'Add IP Address' -> Select 'Allow Access from Anywhere' (0.0.0.0/0).")
        print(" 2. Network / Firewall: Your corporate or campus firewall may be blocking outgoing port 27017.")
        print(" 3. Offline Mode: If you have no internet access, install local MongoDB and set:")
        print("    MONGO_URI=mongodb://127.0.0.1:27017/earthscape")
        print("    (or set MONGO_URI_FALLBACK and the app switches automatically)")
        return False

    except ConfigurationError as config_err:
        print("\n[X] CONFIGURATION / DNS ERROR:")
        print(f"    Details: {config_err}")
        print("\nFix: Verify your connection string starts with 'mongodb+srv://' and has valid cluster hostnames.")
        return False

    except Exception as exc:
        print(f"\n[X] UNEXPECTED DATABASE ERROR: {type(exc).__name__}: {exc}")
        return False

def check_fallback():
    """Report the MONGO_URI_FALLBACK connection, which the app uses when the primary fails."""
    fallback = (os.getenv("MONGO_URI_FALLBACK") or "").strip()
    db_name = os.getenv("DB_NAME", "earthscape")

    print(" Dual mode: primary unavailable - checking MONGO_URI_FALLBACK")

    if not fallback or "<" in fallback:
        print("[!] MONGO_URI_FALLBACK is not configured in .env.")
        print("    Add:  MONGO_URI_FALLBACK=mongodb://127.0.0.1:27017/earthscape")
        return False

    host = fallback.split("@")[-1].split("/")[0] if "://" in fallback else "MongoDB Server"
    print(f"[*] Testing fallback connection to: {host} (timeout = 8 seconds)...")

    try:
        kwargs = {
            "serverSelectionTimeoutMS": 8000,
            "connectTimeoutMS": 8000,
            "socketTimeoutMS": 8000,
        }
        if "mongodb+srv" in fallback or "tls=true" in fallback.lower():
            kwargs["tlsCAFile"] = certifi.where()
        client = MongoClient(fallback, **kwargs)
        client.admin.command("ping")
        collections = client[db_name].list_collection_names()

        print("\n[+] FALLBACK OK! The application will run on this database.")
        print(f"    - Collections in '{db_name}': {collections if collections else '(None yet - run scripts/restore_mongodb.py)'}")
        client.close()
        return True

    except PyMongoError as exc:
        print(f"\n[X] FALLBACK FAILED ({type(exc).__name__}): {exc}")
        print("\nFix:")
        print(" 1. Start a local server:  scripts\\start_local_mongodb.bat")
        print(" 2. Or install MongoDB Community and run it on port 27017.")
        print(" 3. Then load the data:  .venv\\Scripts\\python scripts\\restore_mongodb.py")
        return False


if __name__ == "__main__":
    success = test_connection()
    if not success:
        success = check_fallback()
    sys.exit(0 if success else 1)

