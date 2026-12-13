# Optional study calendar

For a weekly plan, a chat table is enough. If the learner requests an importable calendar or iOS reminders, use their available days, local hours and preferred alert. Resolve relative dates in their time zone. Keep the study target and next action in each event. Avoid private assessment notes in lock-screen text.

## Input

Use Python 3.9+ with only the standard library. In a private writable directory, create a UTF-8 JSON array covering at most seven consecutive calendar days starting from the first session. Use real dates agreed with the learner in place of the example. Use floating local wall time. A traveller who needs a fixed time zone should use a timezone-aware calendar service instead.

```json
[
  {"start":"2030-04-08T19:30","minutes":25,"title":"IELTS Reading","task":"Try R1. Give evidence for each decision and flag guesses."},
  {"start":"2030-04-10T19:30","minutes":30,"title":"IELTS Writing","task":"Draft W2.1. Submit a thesis and one paragraph with a causal explanation."}
]
```

## Protect available time

When the learner gave time limits or a confirmed exam date, pass a private `limits.json` alongside the plan. Use the [current checkpoint](long-term.md) to resolve exceptions first. Include only remaining study minutes for each eligible local date. Leave out the exam date field until a specific day is confirmed. Rebuild the limits and the affected future sessions together when dates change.

```json
{
  "minutes_by_date": {"2030-04-08": 25, "2030-04-10": 30},
  "exam_date": "2030-04-14"
}
```

Missing or zero-minute dates are unavailable. The checker totals multiple sessions and splits overnight time at local midnight. It rejects study on and after the exam. If there are no available minutes, skip export. Check exact start and end windows against the learner's commitments separately. This checker validates dates and daily totals only.

## Run and verify

From the skill directory, using paths to the private study files, run:

```sh
python scripts/study_week.py week.json week.ics --limits limits.json --alert 10
```

Omit `--limits limits.json` only for a standalone export without availability or an exam cutoff. Omit `--alert` for no embedded alarm. Use `--alert 0` for an on-time alert. The script creates a new file and rejects overlaps and existing outputs. It does not install anything or write to a calendar. Check the event count, dates, durations and alert relative to each start. To revise a week, update the JSON, rerun with a new output filename, then check for duplicate events before reimporting.

Give the learner the file and a short overview. An ICS file is intended for a calendar importer, including Apple Calendar. The receiving calendar and device settings control notifications. Distinguish file creation, import and confirmed delivery. If the host has a scheduling tool, use it only within the learner's requested scope and avoid duplicating reminders. Without file tools, give a copyable schedule with local times.
