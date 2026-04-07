#!/usr/bin/env python3
"""GDDC Attendance Tracker

Usage:
  python attendance.py build              Parse HTML files and write attendance.xlsx
  python attendance.py lookup <email>     Look up an attendee by email
"""

import os
import re
import sys
import glob
from bs4 import BeautifulSoup
from openpyxl import Workbook, load_workbook
from openpyxl.styles import Font

HTML_DIR = os.path.join(os.path.dirname(__file__), "GDDC_Attendance")
EXCEL_PATH = os.path.join(os.path.dirname(__file__), "attendance.xlsx")
PREFIX = "SB Engaged - Game Development & Design Club - "
SUFFIX = " - Track Attendance.html"
ILLEGAL_CHARS = re.compile(r'[/\\?*\[\]:]')


def event_name_from_path(path):
    name = os.path.basename(path)
    if name.startswith(PREFIX):
        name = name[len(PREFIX):]
    if name.endswith(SUFFIX):
        name = name[:-len(SUFFIX)]
    return name


def safe_sheet_name(name):
    name = ILLEGAL_CHARS.sub("-", name)
    return name[:31]


def parse_html(path):
    """Return list of (name, email) for all 'Attended' rows in the file."""
    with open(path, encoding="utf-8") as f:
        soup = BeautifulSoup(f.read(), "html.parser")

    table = soup.find("table")
    if not table:
        return []

    attendees = []
    for row in table.find_all("tr"):
        attendee_cell = row.find("td", {"data-label": "Attendee"})
        attendance_cell = row.find("td", {"data-label": "Attendance"})
        if not attendee_cell or not attendance_cell:
            continue

        checked = attendance_cell.find("input", {"checked": "checked"})
        if not checked or checked.get("value") != "Attended":
            continue

        parts = attendee_cell.get_text(separator="\n").strip().split("\n")
        name = parts[0].strip()
        email = parts[1].strip().strip("()").lower() if len(parts) > 1 else ""
        if name and email:
            attendees.append((name, email))

    return attendees


def build():
    html_files = sorted(glob.glob(os.path.join(HTML_DIR, "*.html")))
    if not html_files:
        print(f"No HTML files found in {HTML_DIR}")
        sys.exit(1)

    # {email: (name, [event_name, ...])}
    summary = {}
    events = []  # [(event_name, [(name, email), ...])]

    for path in html_files:
        event = event_name_from_path(path)
        attendees = parse_html(path)
        events.append((event, attendees))

        for name, email in attendees:
            if email not in summary:
                summary[email] = (name, [])
            summary[email][1].append(event)

    wb = Workbook()

    # Summary sheet
    ws_summary = wb.active
    ws_summary.title = "Summary"
    header = ["Name", "Email", "Events Attended"]
    ws_summary.append(header)
    for cell in ws_summary[1]:
        cell.font = Font(bold=True)

    for email, (name, attended_events) in sorted(summary.items(), key=lambda x: x[1][0].lower()):
        ws_summary.append([name, email, len(attended_events)])

    # Per-event sheets
    for event_name, attendees in events:
        sheet_name = safe_sheet_name(event_name)
        ws = wb.create_sheet(title=sheet_name)
        ws.append(["Name", "Email"])
        for cell in ws[1]:
            cell.font = Font(bold=True)
        for name, email in sorted(attendees, key=lambda x: x[0].lower()):
            ws.append([name, email])

    wb.save(EXCEL_PATH)
    print(f"Built {EXCEL_PATH}")
    print(f"  {len(summary)} unique attendees across {len(events)} events")


def lookup(email):
    email = email.lower().strip()

    if not os.path.exists(EXCEL_PATH):
        print("attendance.xlsx not found. Run 'python attendance.py build' first.")
        sys.exit(1)

    wb = load_workbook(EXCEL_PATH, read_only=True)

    # Find person in Summary
    ws_summary = wb["Summary"]
    found_name = None
    found_count = None
    for row in ws_summary.iter_rows(min_row=2, values_only=True):
        if row[1] and row[1].lower() == email:
            found_name, _, found_count = row
            break

    if not found_name:
        print(f"No record found for {email}.")
        return

    # Collect events attended
    attended = []
    for sheet_name in wb.sheetnames:
        if sheet_name == "Summary":
            continue
        ws = wb[sheet_name]
        for row in ws.iter_rows(min_row=2, values_only=True):
            if row[1] and row[1].lower() == email:
                attended.append(sheet_name)
                break

    print(f"Name:             {found_name}")
    print(f"Events Attended:  {found_count}")
    print("Events:")
    for event in attended:
        print(f"  - {event}")


def main():
    if len(sys.argv) < 2:
        print(__doc__)
        sys.exit(1)

    cmd = sys.argv[1].lower()
    if cmd == "build":
        build()
    elif cmd == "lookup":
        if len(sys.argv) < 3:
            print("Usage: python attendance.py lookup <email>")
            sys.exit(1)
        lookup(sys.argv[2])
    else:
        print(f"Unknown command: {cmd}")
        print(__doc__)
        sys.exit(1)


if __name__ == "__main__":
    main()
