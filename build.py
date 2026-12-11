#!/usr/bin/env python3
import json, hashlib, datetime
from zoneinfo import ZoneInfo

TZ = ZoneInfo("Pacific/Honolulu")

def parse(s, allday=False):
    if allday:
        return datetime.datetime.strptime(s, "%Y-%m-%d").date()
    d = datetime.datetime.fromisoformat(s)
    if d.tzinfo is None:
        d = d.replace(tzinfo=TZ)
    return d.astimezone(datetime.timezone.utc)

def fmt(dt):
    return dt.strftime("%Y%m%dT%H%M%SZ")

def esc(t):
    return (t or "").replace("\\", "\\\\").replace(";", "\\;").replace(",", "\\,").replace("\n", "\\n")

def fold(line):
    out, cur = [], line
    while len(cur.encode()) > 73:
        cut = 73
        while len(cur[:cut].encode()) > 73:
            cut -= 1
        out.append(cur[:cut])
        cur = " " + cur[cut:]
    out.append(cur)
    return "\r\n".join(out)

data = json.load(open("/home/sprite/work/calendar/events.json"))
lines = [
    "BEGIN:VCALENDAR",
    "VERSION:2.0",
    "PRODID:-//Olly//Live Calendar//EN",
    "CALSCALE:GREGORIAN",
    "METHOD:PUBLISH",
    "X-WR-CALNAME:" + esc(data["calendar_name"]),
    "X-WR-TIMEZONE:" + data["timezone"],
    "REFRESH-INTERVAL;VALUE=DURATION:PT15M",
    "X-PUBLISHED-TTL:PT15M",
]
for e in data["events"]:
    allday = bool(e.get("allDay"))
    uid = e.get("id") or hashlib.sha1((e["title"] + e["start"]).encode()).hexdigest()[:16]
    lines.append("BEGIN:VEVENT")
    lines.append("UID:" + uid + "@olly.cal")
    lines.append("DTSTAMP:" + datetime.datetime.now(datetime.timezone.utc).strftime("%Y%m%dT%H%M%SZ"))
    if allday:
        lines.append("DTSTART;VALUE=DATE:" + e["start"].replace("-", ""))
        end = e.get("end") or e["start"]
        lines.append("DTEND;VALUE=DATE:" + end.replace("-", ""))
    else:
        lines.append("DTSTART:" + fmt(parse(e["start"])))
        end = e.get("end") or (datetime.datetime.fromisoformat(e["start"]).replace(tzinfo=TZ) + datetime.timedelta(hours=1)).isoformat()
        lines.append("DTEND:" + fmt(parse(end)))
    lines.append("SUMMARY:" + esc(e["title"]))
    if e.get("location"):
        lines.append("LOCATION:" + esc(e["location"]))
    if e.get("notes"):
        lines.append("DESCRIPTION:" + esc(e["notes"]))
    if e.get("rrule"):
        lines.append("RRULE:" + e["rrule"])
    lines.append("END:VEVENT")
lines.append("END:VCALENDAR")
open("/home/sprite/work/calendar/cal.ics", "w").write("\r\n".join(fold(l) for l in lines) + "\r\n")
print("events:", len(data["events"]))
