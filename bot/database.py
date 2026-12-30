"""Memory: what happened to every PDF, so a second run never repeats work."""
import hashlib
import sqlite3
from contextlib import closing
from datetime import datetime
from pathlib import Path

from bot import config


def connect():
    Path(config.DB_PATH).parent.mkdir(parents=True, exist_ok=True)
    db = sqlite3.connect(config.DB_PATH)
    db.row_factory = sqlite3.Row
    return db


def setup():
    with closing(connect()) as db:
        db.execute("""CREATE TABLE IF NOT EXISTS invoices (
            file_id TEXT PRIMARY KEY, filename TEXT, trn TEXT, invoice_no TEXT,
            data TEXT, status TEXT, reason TEXT, updated_at TEXT)""")
        db.execute("""CREATE TABLE IF NOT EXISTS audit_log (
            id INTEGER PRIMARY KEY, time TEXT, filename TEXT, status TEXT, reason TEXT)""")
        db.commit()


def make_file_id(path):
    path = Path(path)
    return path.name + ":" + hashlib.sha256(path.read_bytes()).hexdigest()


def is_finished(file_id):
    """Failed files are tried again. Everything else is finished for the bot."""
    with closing(connect()) as db:
        row = db.execute("SELECT status FROM invoices WHERE file_id = ?", (file_id,)).fetchone()
    return row is not None and row["status"] != "Failed"


def is_duplicate(invoice, file_id):
    # A copy waiting for review must not make the original look like a duplicate.
    with closing(connect()) as db:
        row = db.execute(
            """SELECT 1 FROM invoices WHERE trn = ? AND invoice_no = ?
               AND file_id != ? AND status != 'Rejected'
               AND NOT (status = 'Needs review' AND reason LIKE '%Duplicate:%')""",
            (invoice.trn, invoice.invoice_no, file_id),
        ).fetchone()
    return row is not None


def save_result(file_id, filename, invoice, status, reason):
    now = datetime.now().isoformat(sep=" ", timespec="seconds")
    values = (
        file_id, filename,
        invoice.trn if invoice else None,
        invoice.invoice_no if invoice else None,
        invoice.model_dump_json() if invoice else None,
        status, reason, now,
    )
    with closing(connect()) as db:
        db.execute("INSERT OR REPLACE INTO invoices VALUES (?, ?, ?, ?, ?, ?, ?, ?)", values)
        db.execute("INSERT INTO audit_log (time, filename, status, reason) VALUES (?, ?, ?, ?)",
                   (now, filename, status, reason))
        db.commit()


def get_results(status=None):
    query = "SELECT * FROM invoices"
    values = ()
    if status:
        query += " WHERE status = ?"
        values = (status,)
    with closing(connect()) as db:
        return [dict(row) for row in db.execute(query + " ORDER BY filename", values)]


def get_audit_log():
    with closing(connect()) as db:
        return [dict(row) for row in db.execute(
            "SELECT time, filename, status, reason FROM audit_log ORDER BY id")]
