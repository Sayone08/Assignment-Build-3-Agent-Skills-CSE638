---
name: data-cleaner
description: "Checks and cleans CSV or Excel files: finds missing values, duplicate rows, invalid numbers and outliers, then writes a cleaned copy. Use when the user asks to check, clean, fix, deduplicate or assess the quality of a .csv, .tsv or .xlsx file."
---

# Data Cleaner

Run the script below. Do not write your own cleaning code.

`SKILL_FOLDER` means the folder that holds this SKILL.md. It is NOT the user's working folder. Replace `SKILL_FOLDER` with that folder's full path in every command. Use `python3` if `python` is not found.

## Workflow

1. Find the data file the user means. If more than one file could match, ask which one and stop. Do not open or judge the data yourself; the script does that.
2. Check the file (this changes nothing):
   `python "SKILL_FOLDER/scripts/clean.py" profile "DATA_FILE"`
3. If the output says a package is missing, run this once, then repeat step 2:
   `python -m pip install -r "SKILL_FOLDER/requirements.txt"`
4. Tell the user what the profile found, using only the numbers printed by the script.
5. If the user only asked to check the data, stop here.
6. Clean into a new file. Name it after the original with `_cleaned` added (for `sales_raw.csv` use `sales_raw_cleaned.csv`):
   `python "SKILL_FOLDER/scripts/clean.py" clean "DATA_FILE" --out "NAME_cleaned.csv"`
   Add an option only if the user asked for it:
   - `--fill-median` fills missing numbers with the column median
   - `--blank-invalid` empties text found in number columns
   - `--flag-outliers` adds an `outlier_in` column
   - `--keep-duplicates` keeps duplicate rows
7. Stop and report: the output file name, the change lines exactly as the script printed them, and the script's last table. Do not recount. Do not run more commands.

For Excel, add `--sheet "SHEET_NAME"` to pick a sheet (default is the first one).

## Rules

- Never modify, rename, move or delete the original file.
- Never delete outliers. They may be real values; only report or flag them.
- Never invent values or numbers. Report only what the script printed.
- The only rows the script removes are duplicates. Never say any other row was removed.
- Never fill missing data unless the user asked for it.
- If the script prints `ERROR`, show the message to the user. Do not work around it.
