"""Write one private week of floating local-time study events. No network."""
import argparse
import json
import uuid
from datetime import datetime, timedelta, timezone
from pathlib import Path


def escape(value):
    return (value.replace("\\", "\\\\").replace("\r\n", "\n").replace("\r", "\n")
            .replace("\n", "\\n").replace(";", "\\;").replace(",", "\\,"))


def fold(line):
    """Keep each physical line within 75 UTF-8 octets."""
    buf = bytearray()
    for ch in line:
        encoded = ch.encode("utf-8")
        if len(buf) + len(encoded) > 75:
            yield bytes(buf)
            buf = bytearray(b" ")
        buf.extend(encoded)
    yield bytes(buf)


def render(items, alert=None):
    if not isinstance(items, list) or not items:
        raise ValueError("Provide a nonempty JSON array")
    if alert is not None and (type(alert) is not int or not 0 <= alert <= 1440):
        raise ValueError("Alert must be 0 to 1440 minutes before the event")
    sessions = []
    for row in items:
        if not isinstance(row, dict) or set(row) != {"start", "minutes", "title", "task"}:
            raise ValueError("Each entry needs exactly start, minutes, title and task")
        for field in ("start", "title", "task"):
            val = row[field]
            if not isinstance(val, str) or not val.strip() or any(
                ord(c) < 32 and c not in "\r\n" for c in val
            ):
                raise ValueError("Invalid field: " + field)
        start = datetime.strptime(row["start"], "%Y-%m-%dT%H:%M")
        minutes = row["minutes"]
        if type(minutes) is not int or not 1 <= minutes <= 1440:
            raise ValueError("Duration must be 1 to 1440 minutes")
        sessions.append((start, start + timedelta(minutes=minutes), row["title"], row["task"]))
    sessions.sort()
    limit = sessions[0][0].date() + timedelta(days=7)
    stamp = datetime.now(timezone.utc).strftime("%Y%m%dT%H%M%SZ")
    lines = ["BEGIN:VCALENDAR", "VERSION:2.0", "PRODID:-//Ultimate IELTS Coach//Study Week//EN"]
    last_end = None
    for start, end, title, task in sessions:
        if last_end and start < last_end:
            raise ValueError("Overlapping sessions")
        if (end - timedelta(seconds=1)).date() >= limit:
            raise ValueError("Keep all sessions within seven calendar days")
        last_end = end
        uid = uuid.uuid5(uuid.NAMESPACE_URL, "ielts-study:" + start.isoformat() + ":" + title)
        lines.extend(["BEGIN:VEVENT", f"UID:{uid}@study.invalid", "DTSTAMP:" + stamp,
                      start.strftime("DTSTART:%Y%m%dT%H%M%S"),
                      end.strftime("DTEND:%Y%m%dT%H%M%S"),
                      "SUMMARY:" + escape(title), "DESCRIPTION:" + escape(task)])
        if alert is not None:
            trigger = f"-PT{alert}M" if alert else "PT0S"
            lines.extend(["BEGIN:VALARM", "ACTION:DISPLAY", "TRIGGER:" + trigger,
                          "DESCRIPTION:" + escape(title), "END:VALARM"])
        lines.append("END:VEVENT")
    lines.append("END:VCALENDAR")
    return b"".join(part + b"\r\n" for line in lines for part in fold(line))


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("plan", type=Path)
    parser.add_argument("output", type=Path)
    parser.add_argument("--alert", type=int, help="minutes before start, 0 for on time")
    args = parser.parse_args()
    try:
        if args.output.suffix.lower() != ".ics":
            raise ValueError("Choose a new .ics output path")
        items = json.loads(args.plan.read_text(encoding="utf-8-sig"))
        result = render(items, args.alert)
        with args.output.open("xb") as stream:
            stream.write(result)
    except (ValueError, OverflowError, OSError) as exc:
        parser.error(str(exc))
    print(f"Exported {len(items)} study sessions to {args.output}")


if __name__ == "__main__":
    main()
