# global-multi-user-scheduler

CS485 class project. Finds meeting times that work across timezones, using a Google Sheet as the UI.

## How to demo

The bundled Sheet (link in submission email) has four tabs. Two are visible: **Availability** (where users add their windows) and **Schedule** (the user-facing view of recommended slots). The other two (Config, Results) are hidden backend tabs.

To run: with `credentials.json` in place, `pip install -r requirements.txt` and `python main.py`. The script reads Availability, computes overlapping slots, writes them to Results, and Schedule auto-updates via formulas.

The pre-loaded demo data has 10 people across 9 timezones including Kolkata (+5:30) and Tehran (+3:30), plus Tokyo and Shanghai with midnight crossings, designed to exercise every feature in one run.

## How it works

For each Availability row, converts the local window to UTC at 1-minute precision. Groups rows by name (so split availability unions correctly), intersects across people, slices each overlap into `meeting_duration_min` candidate slots, returns the earliest `top_n` chronologically.

DST and fractional offsets are handled by stdlib `zoneinfo`. The Timezone dropdown has 26 IANA zones with UTC offset hints. Set `End = 00:00` to mean "end of day"; for windows that wrap past midnight (22:00 to 02:00), use two rows on consecutive dates.

Three modules: `sheets.py` (I/O), `scheduler.py` (algorithm), `main.py` (entry point).

## Limitations

- Designed for ~10 participants (not enforced).
- Cross-midnight windows like 22:00 to 02:00 need two rows; only the exact end-at-midnight case is special-cased.
- Fails loud on bad input. Sheet validation handles formatting; the code asserts the rest.

## AI-assisted development

Per the CS485 assignment requirements, built with Claude Code. The commit history is the evidence; `git log --oneline` reads as a story of decisions, including:

- 30-min bucket grid pivoted to 1-min (the 30-min boundary was arbitrary, and 1-min unlocked fractional offsets later).
- One-range-per-overlap pivoted to sliced `meeting_duration_min` candidates (the rubric asks for *recommendations*, not a window).
- Rows-as-participants pivoted to grouped-by-name (so split availability works correctly).
- Whole-hour offset assert dropped after demonstrating it was artificial, unlocking India and Iran.