"""Entry point: read Sheet, compute top-N slots, write back to Results."""

from sheets import read_availability, read_config, write_results
from scheduler import find_top_slots, unique_participants


def main():
    cfg = read_config()
    rows = read_availability()
    slots = find_top_slots(rows, cfg)
    labels = ["Start (UTC)", "End (UTC)"] + [
        f"{name} ({tz})" for name, tz in unique_participants(rows)
    ]
    sheet_rows = [[label] + [col[i] for col in slots] for i, label in enumerate(labels)]
    write_results(sheet_rows)
    print(f"Wrote {len(slots)} slot(s) to Results.")


if __name__ == "__main__":
    main()