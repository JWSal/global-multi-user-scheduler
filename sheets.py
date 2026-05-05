"""Auth round-trip verification for the scheduler.

Authenticates with credentials.json, opens the Sheet by key, reads one
known cell from the Config tab, and prints it. If this prints the right
value, the credential pipeline works end-to-end and the rest of the I/O
layer (Story 4) can build on top of it.
"""

import gspread
from google.oauth2.service_account import Credentials

SPREADSHEET_ID = "1vFrHzjb_jEIxB8JI4ThZGnVBib3Jt8dFPUCwU-iHCh4"
SCOPES = [
    "https://www.googleapis.com/auth/spreadsheets",
    "https://www.googleapis.com/auth/drive",
]


def _client():
    creds = Credentials.from_service_account_file("credentials.json", scopes=SCOPES)
    return gspread.authorize(creds)


if __name__ == "__main__":
    sheet = _client().open_by_key(SPREADSHEET_ID)
    config = sheet.worksheet("Config")
    value = config.acell("B1").value
    print(f"Config!B1 = {value!r}")
