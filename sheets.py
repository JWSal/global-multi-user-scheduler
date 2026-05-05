"""I/O layer for the scheduler.

Reads Config and Availability tabs into typed dataclasses and writes
results back to the Results tab. One read per tab, one batched write —
fail loud on any malformed input.
"""

import os
from dataclasses import dataclass
from datetime import date, datetime, time, timedelta
from functools import cache
from pathlib import Path

import gspread
from google.oauth2.service_account import Credentials

_env_file = Path(__file__).parent / ".env"
if _env_file.exists():
    for _line in _env_file.read_text().splitlines():
        _line = _line.strip()
        if _line and not _line.startswith("#") and "=" in _line:
            _k, _, _v = _line.partition("=")
            os.environ.setdefault(_k.strip(), _v.strip().strip('"').strip("'"))

SPREADSHEET_ID = os.environ["SPREADSHEET_ID"]
SCOPES = [
    "https://www.googleapis.com/auth/spreadsheets",
    "https://www.googleapis.com/auth/drive",
]

# Sheets stores dates and times as serial numbers — days since this epoch.
_SHEETS_EPOCH = date(1899, 12, 30)


@dataclass
class Config:
    meeting_duration_min: int
    top_n: int


@dataclass
class AvailabilityRow:
    name: str
    tz: str
    meeting_date: date
    start_time: time
    end_time: time


@cache
def _sheet():
    creds = Credentials.from_service_account_file("credentials.json", scopes=SCOPES)
    return gspread.authorize(creds).open_by_key(SPREADSHEET_ID)


def _to_date(value) -> date:
    if isinstance(value, str):
        return date.fromisoformat(value)
    return _SHEETS_EPOCH + timedelta(days=int(value))


def _to_time(value) -> time:
    if isinstance(value, str):
        return datetime.strptime(value, "%H:%M").time()
    total_seconds = int(round(float(value) * 86400))
    h, rem = divmod(total_seconds, 3600)
    m, _ = divmod(rem, 60)
    return time(h, m)


def read_config() -> Config:
    rows = _sheet().worksheet("Config").get(
        "A1:B10", value_render_option="UNFORMATTED_VALUE"
    )
    by_key = {row[0]: row[1] for row in rows if len(row) >= 2}
    return Config(
        meeting_duration_min=int(by_key["meeting_duration_min"]),
        top_n=int(by_key["top_n"]),
    )


def read_availability() -> list[AvailabilityRow]:
    rows = _sheet().worksheet("Availability").get(
        "A1:E1000", value_render_option="UNFORMATTED_VALUE"
    )
    result = []
    for row in rows[1:]:
        if not (row and row[0]):
            continue
        assert len(row) >= 5, f"availability row {row} is missing columns"
        result.append(AvailabilityRow(
            name=str(row[0]),
            tz=str(row[1]).split(" ")[0],
            meeting_date=_to_date(row[2]),
            start_time=_to_time(row[3]),
            end_time=_to_time(row[4]),
        ))
    return result


def write_results(rows: list[list]) -> None:
    ws = _sheet().worksheet("Results")
    ws.batch_clear(["A1:Z1000"])
    ws.update(range_name="A1", values=rows)


if __name__ == "__main__":
    print("Config:", read_config())
    avail = read_availability()
    print(f"Availability ({len(avail)} rows):")
    for row in avail:
        print(f"  {row}")
