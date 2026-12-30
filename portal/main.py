import hashlib
import hmac
import os
import sqlite3
import time
from contextlib import closing
from datetime import date
from decimal import Decimal
from pathlib import Path

from dotenv import load_dotenv
from fastapi import Depends, FastAPI, HTTPException
from fastapi.security import HTTPAuthorizationCredentials, HTTPBearer
from fastapi.staticfiles import StaticFiles
from pydantic import BaseModel

load_dotenv()
PORTAL_USERNAME = os.environ["PORTAL_USERNAME"]
PORTAL_PASSWORD = os.environ["PORTAL_PASSWORD"]
LOGIN_SECONDS = 60 * 60

# On Vercel only /tmp can be written to, and it is temporary.
HERE = Path(__file__).parent
DB_PATH = "/tmp/portal.db" if os.getenv("VERCEL") else str(HERE / "portal.db")

app = FastAPI(title="Finance Portal (Demo)")
bearer = HTTPBearer()


class LoginRequest(BaseModel):
    username: str
    password: str


class Invoice(BaseModel):
    supplier: str
    trn: str
    invoice_no: str
    po_number: str
    invoice_date: date
    amount: Decimal
    vat: Decimal
    total: Decimal


with closing(sqlite3.connect(DB_PATH)) as db:
    db.execute("""
        CREATE TABLE IF NOT EXISTS invoices (
            id INTEGER PRIMARY KEY,
            supplier TEXT, trn TEXT, invoice_no TEXT, po_number TEXT,
            invoice_date TEXT, amount TEXT, vat TEXT, total TEXT,
            UNIQUE (trn, invoice_no)
        )
    """)
    db.commit()


def sign(expires):
    """Only someone who knows the password can create this signature."""
    return hmac.new(PORTAL_PASSWORD.encode(), expires.encode(), hashlib.sha256).hexdigest()


def require_login(credentials: HTTPAuthorizationCredentials = Depends(bearer)):
    expires, _, signature = credentials.credentials.partition(".")
    genuine = hmac.compare_digest(signature.encode(), sign(expires).encode())
    if not genuine or int(expires) < time.time():
        raise HTTPException(status_code=401, detail="Please log in again")


@app.post("/api/login")
def login(data: LoginRequest):
    if data.username != PORTAL_USERNAME or data.password != PORTAL_PASSWORD:
        raise HTTPException(status_code=401, detail="Invalid username or password")

    expires = str(int(time.time()) + LOGIN_SECONDS)
    return {"token": f"{expires}.{sign(expires)}"}


@app.post("/api/invoices", status_code=201, dependencies=[Depends(require_login)])
def add_invoice(invoice: Invoice):
    try:
        with closing(sqlite3.connect(DB_PATH)) as db:
            db.execute(
                """INSERT INTO invoices
                   (supplier, trn, invoice_no, po_number, invoice_date, amount, vat, total)
                   VALUES (:supplier, :trn, :invoice_no, :po_number,
                           :invoice_date, :amount, :vat, :total)""",
                invoice.model_dump(mode="json"),
            )
            db.commit()
    except sqlite3.IntegrityError:
        raise HTTPException(status_code=409, detail="Invoice already exists")
    return {"message": f"Invoice {invoice.invoice_no} saved"}


# When hosted, FastAPI also shows the built React pages. This must stay last.
if (HERE / "static").is_dir():
    app.mount("/", StaticFiles(directory=HERE / "static", html=True), name="web")
