# Sample public-source fact check

This sample checks three claims about importing CSV. Each verdict links to the source that supports it. The local reproduction uses fictional rows and can be rerun with Python 3.

| Claim | Verdict | Evidence |
| --- | --- | --- |
| A CSV field can contain a comma that is part of its value. | Supported. | RFC 4180 shows how to enclose fields containing commas in double quotes. The first data row of the fixture parses into two fields. [RFC 4180, section 2, rule 6](https://www.rfc-editor.org/rfc/rfc4180.html#section-2) |
| Counting physical lines gives the number of CSV records. | False in general. | A field can contain a line break. The fixture has four physical lines and three records including the header. The last record spans two physical lines. [RFC 4180, section 2, rule 6](https://www.rfc-editor.org/rfc/rfc4180.html#section-2) |
| Python's `csv.reader` returns a numeric field as a string by default. | Supported for the default reader. | The default reader returns fields as strings. The fixture confirms that `12` remains a string. Python documents numeric conversion as an option for non-quoted fields. [Python 3.13 CSV reader](https://docs.python.org/3.13/library/csv.html#csv.reader) |

## Reproduce

```sh
python verify.py
```

Expected result is three records, four physical lines, with record values matching the table. These checks cover quoted fields in a comma-delimited file. Other delimiters and application-specific imports need their own fixture.
