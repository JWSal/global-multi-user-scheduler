"""Pure scheduling logic — no Sheet I/O.

Story 5: convert each AvailabilityRow into the set of 30-min UTC buckets
it covers. Bucket index = unix timestamp seconds // 1800, so the integer
labels are independent of any reference week — set intersection still works.
"""

from datetime import datetime, timezone
from zoneinfo import ZoneInfo

from sheets import AvailabilityRow

BUCKET_MINUTES = 30
BUCKET_SECONDS = BUCKET_MINUTES * 60


def buckets_for_row(row: AvailabilityRow) -> set[int]:
    assert row.start_time.minute in (0, 30), f"start_time {row.start_time} not on :00/:30"
    assert row.end_time.minute in (0, 30), f"end_time {row.end_time} not on :00/:30"

    tz = ZoneInfo(row.tz)
    start_local = datetime.combine(row.meeting_date, row.start_time, tzinfo=tz)
    end_local = datetime.combine(row.meeting_date, row.end_time, tzinfo=tz)

    offset = start_local.utcoffset()
    assert offset is not None and offset.total_seconds() % 3600 == 0, \
        f"timezone {row.tz} has non-whole-hour offset"

    start_idx = int(start_local.astimezone(timezone.utc).timestamp()) // BUCKET_SECONDS
    end_idx = int(end_local.astimezone(timezone.utc).timestamp()) // BUCKET_SECONDS

    return set(range(start_idx, end_idx))


if __name__ == "__main__":
    from sheets import read_availability
    for row in read_availability():
        b = buckets_for_row(row)
        print(f"{row.name:8s} {row.tz:20s} {row.meeting_date} {len(b)} buckets, range [{min(b)}..{max(b)}]")