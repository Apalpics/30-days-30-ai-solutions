# Data Cleaning Assistant for CSV Files

Day 4 of my 30-day project challenge.

A command line tool that reads a messy CSV file, tells you what is wrong with it, and writes a cleaned copy plus a report that lists every change it made. Things it is not sure about are flagged for a person to check instead of being "fixed" silently.

## Why I built it

Almost every data project I have done at university started with the same hour of boring work: dates in three formats, prices typed as `RM 1,049.00`, `N/A` and `-` meaning "empty", and the same city spelled `Kuala Lumpur`, `kuala lumpur ` and `KUALA LUMPUR`. I wanted one command that does that first pass for me and, just as important, explains what it did, so I can trust the cleaned file and still spot the rows that need a human decision.

## Features

- **Profile before cleaning:** detected type, missing values, unique values, bad values (with examples), extra spaces and case variants for every column
- **Cleaning steps, each logged:**
  - column names to `snake_case` (duplicate names get `_2`)
  - trims and squeezes extra spaces
  - turns markers like `N/A`, `null`, `-`, `none` into real blanks
  - removes completely empty rows
  - converts numbers (handles `RM`, `$`, thousands separators) and integers
  - converts dates in mixed formats (`2026-11-02`, `03/11/2026`, `4 Nov 2026`, `2026/11/06`) to `YYYY-MM-DD`, day first by default with a `--month-first` option
  - unifies spelling of labels that only differ by case, like `Delivered` / `delivered` / `DELIVERED`
  - removes duplicate rows *after* cleaning, so rows that only differed by spacing or case are caught too
- **Warnings, never auto-changed:** negative values in a mostly positive column, unusual values (3 × IQR rule), blank or repeated values in key-like ID columns
- **Reports:** Markdown for people, JSON for other tools, and a short terminal summary
- **Summary in plain English:** written by Claude when an API key is set, or by offline rules otherwise, so it always works without a key

## How it works

```
messy.csv ──► read_raw_csv()   every cell read as text, pandas guesses nothing
                  │
                  ├──► profile()   what is wrong, per column (the "before" picture)
                  │
                  └──► clean()     rename → trim → missing markers → empty rows
                                   → types → spelling → duplicates
                                   + find_warnings()  (reported, not changed)
                                          │
                       build_report() ◄───┘
                          │
                          ├──► summarise()  Claude (claude-sonnet-5-5) or offline rules
                          └──► cleaned CSV, report.md, report.json
```

- `csvclean/detect.py` has the small rules: missing markers, number and date parsing, and type inference. A column is converted only when at least 80% of its values fit the type; the rest become blanks and are listed in the report. Codes with leading zeros such as `0123` stay as text.
- `csvclean/cleaner.py` runs the steps in order and records a sentence for each one.
- `csvclean/summary.py` sends only the report facts (counts, changes, warnings), never the raw rows, to Claude, and falls back to the offline summary if the call fails.

## Setup

```bash
cd 04-csv-data-cleaning-assistant
python -m venv .venv && source .venv/bin/activate   # Windows: .venv\Scripts\activate
pip install -r requirements.txt
cp .env.example .env          # optional: add your ANTHROPIC_API_KEY for the AI summary
```

## Run

```bash
python -m csvclean data/messy_orders.csv -o cleaned.csv --report report.md --json report.json
```

| Option | What it does |
|---|---|
| `-o, --output` | where to write the cleaned CSV (default `<input>_cleaned.csv`) |
| `--report` | write the Markdown report |
| `--json` | write the full report as JSON |
| `--profile-only` | only report problems, do not write a cleaned file |
| `--month-first` | read `03/11/2026` as 11 March instead of 3 November |
| `--offline` | never call the API |

## Example

The sample file [data/messy_orders.csv](data/messy_orders.csv) is a small synthetic list of shop orders I made up for this project (fake customer codes, no real people). It has most of the problems above on purpose.

Before:

```
1002,03/11/2026,C-118,kuala lumpur ,Wireless Mouse,1,"RM 1,049.00",delivered,2026-11-06
1004,4 Nov 2026,C-131,PETALING JAYA,USB-C Cable,three,RM 15.90,Pending,N/A
```

After:

```
1002,2026-11-03,C-118,Kuala Lumpur,Wireless Mouse,1,1049.0,Delivered,2026-11-06
1004,2026-11-04,C-131,Petaling Jaya,USB-C Cable,,15.9,Pending,
```

The `three` in the quantity column is left blank and listed in the report, and the price of 1049 is flagged as unusual. Was it a typo for 49.00? That is a question for a person, so the tool does not guess.

## Demo

Real output from the command above, in offline mode:

- [demo/terminal.txt](demo/terminal.txt): the terminal run
- [demo/report.md](demo/report.md): the Markdown report (overview, column profile, changes, warnings, summary)
- [demo/cleaned_orders.csv](demo/cleaned_orders.csv): the cleaned file, 17 rows in and 15 rows out
- [demo/report.json](demo/report.json): the same report as JSON

## Tests

```bash
pytest -q
```

40 tests cover the parsing rules, profiling, every cleaning step, the warnings, the Markdown report, the CLI, and the AI summary (with a fake client, so no key or network is needed, including the fallback when the API call fails). They pass on pandas 2.2 and pandas 3.

## What I learned

- Reading every cell as text (`dtype=str, keep_default_na=False`) and deciding types myself made the tool predictable. When pandas guesses, a single `three` silently turns a whole column into text, and `NA` might be a real value.
- Order matters in a cleaning pipeline. Removing duplicates last, after trimming and fixing case, caught a duplicate that a raw comparison missed.
- Separating "fix" from "flag" is the key design choice. Trimming spaces is always safe, but changing a negative quantity or a strange price is a business decision, so those only go in the report.

## Next steps

- A config file to mark columns as "never convert" or to add custom missing markers
- Fuzzy matching for near-duplicate labels such as `Petaling Jya`
- An Excel (`.xlsx`) input option
