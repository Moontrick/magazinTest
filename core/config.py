from pathlib import Path

PROJECT_ROOT = Path(__file__).resolve().parent.parent

LOGS_DIR = PROJECT_ROOT / "logs"
SCREENSHOTS_DIR = LOGS_DIR / "screenshots"
LOG_FILE = LOGS_DIR / "autotest.log"


def ensure_log_directories() -> None:
    LOGS_DIR.mkdir(parents=True, exist_ok=True)
    SCREENSHOTS_DIR.mkdir(parents=True, exist_ok=True)


CATALOG_SOFAS_URL = (
    "https://mebelmart-saratov.ru/myagkaya_mebel_v_saratove/divanyi_v_saratove"
)


DEFAULT_TIMEOUT_MS = 30_000
