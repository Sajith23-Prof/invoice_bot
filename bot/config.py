import os

from dotenv import load_dotenv

load_dotenv()
PORTAL_URL = os.getenv("PORTAL_URL", "http://localhost:5173")
PORTAL_USERNAME = os.environ["PORTAL_USERNAME"]
PORTAL_PASSWORD = os.environ["PORTAL_PASSWORD"]