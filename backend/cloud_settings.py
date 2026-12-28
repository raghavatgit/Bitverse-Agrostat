"""Reads the cloud database address from the FIREBASE_DATABASE_URL setting."""
import os

try:
    from dotenv import load_dotenv
    load_dotenv(os.path.join(os.path.dirname(os.path.abspath(__file__)), ".env"))
except ImportError:
    pass  # Without python-dotenv, only variables set in the terminal are read


def latest_reading_url():
    """Returns the address of the latest reading, or None when the cloud is switched off."""
    base = os.environ.get("FIREBASE_DATABASE_URL", "").strip().rstrip("/")
    return f"{base}/sensorReadings/latest.json" if base else None
