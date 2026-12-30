"""All settings live here, so no other file needs to change when they do."""
import os
from decimal import Decimal

from dotenv import load_dotenv

load_dotenv()

PORTAL_URL = os.getenv("PORTAL_URL", "http://localhost:5173")
PORTAL_USERNAME = os.getenv("PORTAL_USERNAME", "")
PORTAL_PASSWORD = os.getenv("PORTAL_PASSWORD", "")

LLM_API_KEY = os.getenv("LLM_API_KEY", "")
LLM_MODEL = os.getenv("LLM_MODEL", "")
LLM_BASE_URL = os.getenv("LLM_BASE_URL") or None  # None means OpenAI

VAT_RATE = Decimal("0.05")
MAX_ATTEMPTS = 3

INVOICE_FOLDER = "data/invoices"
ORDERS_FILE = "data/purchase_orders.xlsx"
DB_PATH = "output/bot.db"
LOG_FILE = "output/logs/bot.log"
REPORT_FOLDER = "output/reports"
SCREENSHOT_FOLDER = "output/screenshots"
