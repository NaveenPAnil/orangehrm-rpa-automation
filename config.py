
import os
from pathlib import Path

from dotenv import load_dotenv


# --------------------------------------------------
# 1. Project Base Directory
# --------------------------------------------------

BASE_DIR = Path(__file__).resolve().parent


# --------------------------------------------------
# 2. Load Environment Variables
# --------------------------------------------------

load_dotenv(BASE_DIR / ".env")


# --------------------------------------------------
# 3. Flask Configuration
# --------------------------------------------------

SECRET_KEY = os.getenv("SECRET_KEY")


# --------------------------------------------------
# 4. OrangeHRM Configuration
# --------------------------------------------------

ORANGEHRM_URL = os.getenv(
    "ORANGEHRM_URL",
    "https://opensource-demo.orangehrmlive.com"
).rstrip("/")


# --------------------------------------------------
# 5. Browser Configuration
# --------------------------------------------------

HEADLESS = os.getenv(
    "HEADLESS", "false"
).strip().lower() == "true"

WAIT_TIMEOUT = int(
    os.getenv("WAIT_TIMEOUT", "15")
)

PAGE_LOAD_TIMEOUT = int(
    os.getenv("PAGE_LOAD_TIMEOUT", "60")
)

if WAIT_TIMEOUT <= 0 or PAGE_LOAD_TIMEOUT <= 0:
    raise ValueError("Browser timeouts must be positive.")


# --------------------------------------------------
# 6. Project Directories
# --------------------------------------------------

EXPORT_DIR = BASE_DIR / "exports"

LOG_DIR = BASE_DIR / "logs"

SCREENSHOT_DIR = BASE_DIR / "screenshots"


# 7. Create Required Directories

for directory in (EXPORT_DIR, LOG_DIR, SCREENSHOT_DIR):
    directory.mkdir(parents=True, exist_ok=True)


# 8. Output File Paths

CSV_FILE = EXPORT_DIR / "employees.csv"

LOG_FILE = LOG_DIR / "automation.log"
