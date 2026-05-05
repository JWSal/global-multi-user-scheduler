"""Entry point: read Sheet, compute top-N slots, write back to Results."""

from sheets import read_availability, read_config, write_results
from scheduler import find_top_slots


def main():
    cfg = read_config()
    rows = read_availability()
    slots = find_top_slots(rows, cfg)
    write_results(slots)
    print(f"Wrote {len(slots)} slot(s) to Results.")


if __name__ == "__main__":
    main()