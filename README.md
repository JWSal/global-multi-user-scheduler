# global-multi-user-scheduler

CS485 class project. Finds meeting times that work across timezones, using a Google Sheet as the UI.

## What it does

1. Reads each participant's availability (name, timezone, date, start, end) from the `Availability` tab.
2. Buckets every window into 1-minute UTC slots, intersects across all participants.
3. Collapses consecutive overlap into ranges, drops any shorter than `meeting_duration_min`.
4. Writes the earliest `top_n` ranges to the `Results` tab: start/end UTC plus each participant's local time.

DST is handled automatically via stdlib `zoneinfo` and IANA timezone names.

## Setup

1. Create a GCP project, enable the Sheets and Drive APIs, create a service account, download its key as `credentials.json` at the repo root.
2. Create a Google Sheet with three tabs: `Config`, `Availability`, `Results` and share it with the service account email as Editor. Put the spreadsheet ID into `SPREADSHEET_ID` in `sheets.py`.
3. `Config` rows: `meeting_duration_min` and `top_n`.
4. `Availability` columns: Name, Timezone (IANA), Date, Start (HH:MM), End (HH:MM).
5. `pip install -r requirements.txt`, then `python main.py`.

## Limitations (deliberate scope, not oversights)

- **Whole-hour timezone offsets only.** India (+5:30), Nepal (+5:45) would fail an assert. The rubric's example zones (NY, London, Tokyo) are all whole-hour.
- **Single date per row.** No recurring meetings or week-of-day abstraction, each row is one concrete day.
- **No working-hours scoring.** The availability rows themselves are the user's preference; a second scoring layer was redundant.
- **Many participants** (defensible from workplace meeting research; not enforced in code).
- **Fail on bad input** Sheet data validation handles the formatting; the code asserts the rest.

## AI-assisted development

As per the CS485 assignment requirements, this project was built with the assistance of AI tooling, specifically Claude Code. The commit history is the evidence, `git log --oneline` shows the build path including the mid-build pivots:

- day-of-week dropdown → per-row meeting date (day-of-week was unnecessary abstraction)
- 30-min bucket grid → 1-min (the 30-min boundary was arbitrary)
- working-hours scoring → dropped (incoherent across users with different schedules)