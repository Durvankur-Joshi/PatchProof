"""All settings in one place."""
import os
from pathlib import Path

from dotenv import load_dotenv

load_dotenv()

ROOT = Path(__file__).resolve().parents[1]
SOURCE_DIR, TEST_DIR = "src", "tests"
MAX_ATTEMPTS = 3
MAX_TURNS = 8
TEST_TIMEOUT = 120
IMAGE = "patchproof-sandbox"
DAILY_LIMIT = 50

REDIS_URL = os.getenv("REDIS_URL", "redis://localhost:6379/0")
API_TOKEN = os.getenv("API_TOKEN", "")
FRONTEND_ORIGIN = os.getenv("FRONTEND_ORIGIN", "http://localhost:5173")
SANDBOX = os.getenv("SANDBOX", "docker")     # "local" has NO isolation
