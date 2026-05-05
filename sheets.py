"""I/O layer for the scheduler.

Reads Config and Availability tabs into typed dataclasses and writes
results back to the Results tab. One read per tab, one batched write —
fail loud on any malformed input.
"""

from dataclasses import dataclass
from datetime import date, datetime, time, timedelta
from functools import cache

import gspread
from google.oauth2.service_account import Credentials

SPREADSHEET_ID = "1vFrHzjb_jEIxB8JI4ThZGnVBib3Jt8dFPUCwU-iHCh4"
SCOPES = [
    "https://www.googleapis.com/auth/spreadsheets",
    "https://www.googleapis.com/auth/drive",
]

# Sheets stores dates and times as serial numbers — days since this epoch.
_SHEETS_EPOCH = date(1899, 12, 30)


@dataclass
class Config:
    meeting_duration_min: int
    work_hour_start: int
    work_hour_end: int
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
        work_hour_start=int(by_key["work_hour_start"]),
        work_hour_end=int(by_key["work_hour_end"]),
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
            tz=str(row[1]),
            meeting_date=_to_date(row[2]),
            start_time=_to_time(row[3]),
            end_time=_to_time(row[4]),
        ))
    return result


def write_results(rows: list[list]) -> None:
    ws = _sheet().worksheet("Results")
    ws.batch_clear(["A2:Z1000"])
    if rows:
        ws.update(range_name="A2", values=rows)


if __name__ == "__main__":
    print("Config:", read_config())
    avail = read_availability()
    print(f"Availability ({len(avail)} rows):")
    for row in avail:
        print(f"  {row}")
