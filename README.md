# InvoiceBot: AI + RPA Accounts Payable Automation

InvoiceBot reads supplier invoices in PDF, checks them against business rules, and enters the
good ones into a finance portal through the browser. Doubtful invoices go to a person.

This is a portfolio project. All suppliers, invoices and tax numbers are fake.

## The problem
Finance staff often type PDF invoices into a finance system by hand. It is slow and can lead to
typing errors, duplicate payments and payments above the agreed price.

## How it works
```mermaid
flowchart LR
    A[Invoice PDFs] --> B[extractor.py<br/>LLM reads the fields]
    B --> C[validator.py<br/>Python rules]
    C -->|OK| D[portal_bot.py<br/>Playwright]
    C -->|Problem| E[review.py<br/>Person decides]
    E -->|Approved| D
    D --> F[Finance portal<br/>React + FastAPI + SQLite]
    D --> G[reporter.py<br/>Excel report]
    E --> G
```
The LLM only reads. Plain Python rules decide, so every decision has a clear reason.

## Checks
- VAT is 5% of the amount, and amount + VAT equals the total
- The TRN has 15 digits
- The purchase order exists, belongs to the supplier and covers the amount
- The invoice was not received before
- Numbers returned by the LLM really appear in the PDF text

## Set up (Windows PowerShell)
```powershell
python -m venv .venv
.venv\Scripts\Activate.ps1
pip install -r requirements.txt
playwright install chromium
cd portal\frontend
npm install
cd ..\..
```
Copy the settings from `.env.example` into a new file called `.env` and fill them in.

## Run
| Terminal | Command |
|---|---|
| 1, in `portal\frontend` | `npm run dev` |
| 2 | `uvicorn portal.main:app --reload` |
| 3 | `python scripts\make_sample_data.py`, then `python -m bot.main` |

| Command | What it does |
|---|---|
| `python -m bot.main` | Process new invoices with AI |
| `python -m bot.main --no-ai` | Practice mode without an API key; reads only the sample layouts |
| `python -m bot.main --show` | Show the browser while it works |
| `python -m bot.review` | Approve or reject doubtful invoices |
| `python -m scripts.measure_accuracy` | Compare the AI's fields with the answer sheet |
| `python -m pytest` | Run the tests |

## When something goes wrong
- Temporary LLM and login problems are retried up to three times. A wrong password is not.
- Saving an invoice is not retried in the same run, because the portal may already have saved it.
- One bad file does not stop the others. Failed files are tried again in the next run.
- Finished files are skipped, so running the bot twice creates no duplicates.
- Portal form errors save a screenshot. Logs contain short messages, not page contents.

## Limits
- Scanned PDFs without text are sent to review. OCR is not included.
- The portal is a demo with one user and no HTTPS.
