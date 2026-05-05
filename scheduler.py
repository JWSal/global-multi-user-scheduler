"""Pure scheduling logic — no Sheet I/O.

Bucket each AvailabilityRow into 1-min UTC slots, intersect across all
participants, collapse consecutive runs into ranges, return the earliest
top-N as Sheet-ready rows.
"""

from datetime import datetime, timezone
from zoneinfo import ZoneInfo

from sheets import AvailabilityRow, Config

BUCKET_MINUTES = 1
BUCKET_SECONDS = BUCKET_MINUTES * 60


def buckets_for_row(row: AvailabilityRow) -> set[int]:
    assert row.end_time > row.start_time, \
        f"end_time {row.end_time} must be after start_time {row.start_time} for {row.name}"
    tz = ZoneInfo(row.tz)
    start_local = datetime.combine(row.meeting_date, row.start_time, tzinfo=tz)
    end_local = datetime.combine(row.meeting_date, row.end_time, tzinfo=tz)

    offset = start_local.utcoffset()
    assert offset is not None and offset.total_seconds() % 3600 == 0, \
        f"timezone {row.tz} has non-whole-hour offset"

    start_idx = int(start_local.astimezone(timezone.utc).timestamp()) // BUCKET_SECONDS
    end_idx = int(end_local.astimezone(timezone.utc).timestamp()) // BUCKET_SECONDS

    return set(range(start_idx, end_idx))


def unique_participants(rows: list[AvailabilityRow]) -> list[tuple[str, str]]:
    seen: dict[str, str] = {}
    for r in rows:
        if r.name not in seen:
            seen[r.name] = r.tz
    return list(seen.items())


def find_top_slots(rows: list[AvailabilityRow], cfg: Config) -> list[list[str]]:
    if not rows:
        return []

    by_name: dict[str, set[int]] = {}
    for r in rows:
        by_name.setdefault(r.name, set()).update(buckets_for_row(r))

    common = set.intersection(*by_name.values())
    if not common:
        return []

    sorted_buckets = sorted(common)
    runs = []
    run_start = prev = sorted_buckets[0]
    for b in sorted_buckets[1:]:
        if b == prev + 1:
            prev = b
            continue
        runs.append((run_start, prev + 1))
        run_start = prev = b
    runs.append((run_start, prev + 1))

    candidates = []
    for s, e in runs:
        n_slots = (e - s) // cfg.meeting_duration_min
        for k in range(n_slots):
            slot_start = s + k * cfg.meeting_duration_min
            candidates.append((slot_start, slot_start + cfg.meeting_duration_min))
    top = candidates[:cfg.top_n]

    result = []
    for start_b, end_b in top:
        start_utc = datetime.fromtimestamp(start_b * BUCKET_SECONDS, tz=timezone.utc)
        end_utc = datetime.fromtimestamp(end_b * BUCKET_SECONDS, tz=timezone.utc)
        col = [
            start_utc.strftime("%Y-%m-%d %H:%M UTC"),
            end_utc.strftime("%Y-%m-%d %H:%M UTC"),
        ]
        for _name, tz_str in unique_participants(rows):
            tz = ZoneInfo(tz_str)
            s_loc = start_utc.astimezone(tz)
            e_loc = end_utc.astimezone(tz)
            col.append(
                f"{s_loc.strftime('%H:%M')}–{e_loc.strftime('%H:%M')} "
                f"{s_loc.strftime('%Z')} ({s_loc.strftime('%Y-%m-%d')})"
            )
        result.append(col)
    return result


if __name__ == "__main__":
    from sheets import read_availability, read_config
    cfg = read_config()
    rows = read_availability()
    for row in rows:
        b = buckets_for_row(row)
        print(f"{row.name:8s} {row.tz:20s} {row.meeting_date} {len(b)} buckets, range [{min(b)}..{max(b)}]")
    slots = find_top_slots(rows, cfg)
    print(f"\nTop slots ({len(slots)}):")
    for s in slots:
        print(f"  {s}")