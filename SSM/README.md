# SSM - Supermarket Spending Monitor

A local project for collecting and analyzing Norwegian supermarket receipts. Data is
stored in SQLite on this computer.

## Current status

- SQLite database initialization from the command line.
- Shared schema for receipts and product lines.
- Amounts stored as integer øre to avoid rounding errors.
- First planned connector: Trumf/KIWI.

Trumf's page says digital receipts from the last 12 months can be viewed and
downloaded: <https://www.trumf.no/trumf-profil/kvitteringer>. The website does not
document its internal API format, so the connector does not make requests yet. It will
be implemented once we confirm the actual format of an authenticated response, without
guessing endpoints or formats.

## Requirements

- Python 3.11 or later.
- No external packages are required for this initial stage.

## Setup on Windows

From PowerShell, inside this directory:

```powershell
py -m venv .venv
.\.venv\Scripts\python.exe -m ssm init
.\.venv\Scripts\python.exe -m ssm status
```

The database is created at `data/ssm.sqlite3`. That directory is excluded from Git.
To store it elsewhere:

```powershell
.\.venv\Scripts\python.exe -m ssm --db "D:\datos\ssm.sqlite3" init
```

## Privacy

- Do not put passwords, cookies, tokens, or authenticated responses in the code.
- Do not share complete HAR files: they may contain credentials and purchase details.
- Before connecting Trumf, we will inspect a receipt response locally after removing
  sensitive identifiers and headers.
- The local database contains personal purchase information and must not be committed
  to the repository.
