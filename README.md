# global-multi-user-scheduler

CS485 class project. Finds meeting times that work across timezones, using a Google Sheet as the UI.

## What it does

1. Reads each participant's availability (name, timezone, date, start, end) from the `Availability` tab. Multiple rows per person are allowed; split availability ("free morning OR evening") is unioned per name.
2. Buckets every window into 1-minute UTC slots, then intersects across participants.
3. Collapses consecutive overlap into runs, slices each run into non-overlapping `meeting_duration_min` candidate slots.
4. Writes the earliest `top_n` slots to the `Results` tab. Labels go in column A, one slot per column to the right, each slot showing start/end UTC and every participant's local time.

DST is handled automatically via stdlib `zoneinfo` and IANA timezone names.

## Setup

1. Create a GCP project, enable the Sheets and Drive APIs, create a service account, download its key as `credentials.json` at the repo root.
2. Create a Google Sheet with three tabs (`Config`, `Availability`, `Results`) and share it with the service account email as Editor. Put the spreadsheet ID into `SPREADSHEET_ID` in `sheets.py`.
3. `Config` rows: `meeting_duration_min` and `top_n`.
4. `Availability` columns: Name, Timezone (IANA), Date, Start (HH:MM), End (HH:MM). Add one row per availability window. The same person can appear multiple times on the same date with different windows.
5. `pip install -r requirements.txt`, then `python main.py`.

## Limitations (deliberate scope, not oversights)

- **Whole-hour timezone offsets only.** India (+5:30), Nepal (+5:45) would fail an assert. The rubric's example zones (NY, London, Tokyo) are all whole-hour.
- **No midnight-crossing windows.** Each row's `End` must be after `Start` on the same date. To express overnight availability, add two rows on consecutive dates.
- **No working-hours scoring.** The availability rows themselves are the user's preference; a second scoring layer was redundant.
- **Designed for ~10 participants** (defensible from workplace meeting research; not enforced in code).
- **Fails loud on bad input.** Sheet data validation handles the formatting; the code asserts the rest.

## AI-assisted development

As per the CS485 assignment requirements, this project was built with the assistance of AI tooling, specifically Claude Code. The commit history is the evidence; `git log --oneline` shows the build path including the mid-build pivots:

- day-of-week dropdown to per-row meeting date (day-of-week was unnecessary abstraction)
- 30-min bucket grid to 1-min (the 30-min boundary was arbitrary)
- working-hours scoring dropped (incoherent across users with different schedules)
- one-range-per-overlap to sliced `meeting_duration_min` candidates (the rubric asks for *recommendations*, not a window)
- rows-as-participants to grouped-by-name and unioned (so split availability works correctly)