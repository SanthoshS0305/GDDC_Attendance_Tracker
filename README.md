# GDDC Attendance Tracker

Parses SB Engaged attendance HTML exports into an Excel database and provides email-based lookup.

## Setup

```bash
pip install beautifulsoup4 openpyxl
```

## Usage

### Build the database

Parses all HTML files in `GDDC_Attendance/` and writes `attendance.xlsx`.

```bash
python attendance.py build
```

The Excel file contains:
- **Summary** sheet — Name, Email, Events Attended (count) for every unique attendee
- **One sheet per event** — Name and Email of everyone marked Attended

### Look up an attendee

```bash
python attendance.py lookup <email>
```

**Example:**

```
$ python attendance.py lookup wolfie.seawolf@stonybrook.edu

Name:             Wolfie Seawolf
Events Attended:  1
Events:
  - Godot 101
```

If the email isn't in the database:

```
No record found for unknown@stonybrook.edu.
```

## Updating the database

When new HTML files are added to `GDDC_Attendance/`, re-run `build` to regenerate `attendance.xlsx`.
