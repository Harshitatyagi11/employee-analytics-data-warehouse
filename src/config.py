from pathlib import Path
import os
from dotenv import load_dotenv

ROOT = Path(__file__).resolve().parents[1]
load_dotenv(ROOT / ".env")

DB_CONFIG = {
    "host": os.getenv("MYSQL_HOST", "127.0.0.1"),
    "port": int(os.getenv("MYSQL_PORT", "3306")),
    "user": os.getenv("MYSQL_USER", "root"),
    "password": os.getenv("MYSQL_PASSWORD", ""),
    "autocommit": False,
}
RAW_DIR = ROOT / "data" / "raw"
GENERATED_DIR = ROOT / "data" / "generated"
IBM_FILE = RAW_DIR / "WA_Fn-UseC_-HR-Employee-Attrition.csv"
