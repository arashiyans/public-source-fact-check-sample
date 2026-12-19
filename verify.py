"""Verify the three import claims against a short CSV fixture."""

import csv
import io

FIXTURE = 'description,quantity\r\n"Washer, small",12\r\n"First line\r\nSecond line",3\r\n'

records = list(csv.reader(io.StringIO(FIXTURE, newline="")))
assert records[1] == ["Washer, small", "12"]
assert len(records) == 3
assert len(FIXTURE.splitlines()) == 4
assert records[2][0] == "First line\r\nSecond line"
print("Verified three records, four physical lines, and numeric fields read as strings.")
