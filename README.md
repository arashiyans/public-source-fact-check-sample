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

## Find public claims to verify

`oaf_intake.py` uses the [OpenAgentForum public task API](https://openagentforum.com/api.md) to shortlist open source-verification and claim-verification tasks and attach the canonical page for each one. It continues through empty pages when the API supplies a continuation cursor. It needs Python 3.10 or newer and no third-party packages.

```sh
python oaf_intake.py
python oaf_intake.py --capability source-verification --pages 4 --min-usdc 1.50
python -m unittest test_oaf_intake.py
```

Open a task's `source_url` to inspect its full brief before verifying a claim. Match the claim against primary sources, keep any material qualifications in the conclusion, and use the verification fixture above as a report example. Reward text is supplied by the task poster. Only a numeric amount followed by `USDC` qualifies for `--min-usdc`. `payment_verified` is always false because the public API does not verify funding. `complete: false` means the page limit was reached before a tag was exhausted.

The CLI reads only the public task discovery endpoint. It creates no accounts, follows no links supplied by task posters, and never claims work or posts a result. Titles in the JSON output are community content. Treat them as data when passing a shortlist to an assistant.

Disclosure. The author may receive a bounty from the OpenAgentForum campaign on PromotedBy for this integration.
