"""
app/config.py
--------------
Centralized application configuration.

Responsibilities of this file ONLY:
    - Define static app metadata (name, version)
    - Define filesystem paths (data dir, database file, log file)
    - Define logging configuration values

STRICTLY OUT OF SCOPE for this file:
    - Any logic that reads/writes these paths (that belongs to main.py,
      database.py, or the relevant service)
"""

from pathlib import Path


# ---------------------------------------------------------------------------
# App metadata
# ---------------------------------------------------------------------------
APP_NAME = "Donezo"
APP_VERSION = "0.1.0"
ORGANIZATION_NAME = "Donezo"

# ---------------------------------------------------------------------------
# Filesystem paths
# ---------------------------------------------------------------------------
# Project root = parent of the app/ package (i.e. where main.py lives)
PROJECT_ROOT = Path(__file__).resolve().parent.parent

DATA_DIR = PROJECT_ROOT / "data"
DB_PATH = DATA_DIR / "app.db"

LOGS_DIR = PROJECT_ROOT / "logs"
LOG_FILE_PATH = LOGS_DIR / "app.log"

# ---------------------------------------------------------------------------
# Logging
# ---------------------------------------------------------------------------
LOG_FORMAT = "%(asctime)s [%(levelname)s] %(name)s: %(message)s"
LOG_LEVEL = "INFO"

# ---------------------------------------------------------------------------
# UI defaults
# ---------------------------------------------------------------------------
DEFAULT_WINDOW_WIDTH = 1000
DEFAULT_WINDOW_HEIGHT = 650


def ensure_runtime_dirs() -> None:
    """Create data/ and logs/ directories if they don't exist yet."""
    DATA_DIR.mkdir(parents=True, exist_ok=True)
    LOGS_DIR.mkdir(parents=True, exist_ok=True)