#!/usr/bin/env python3
"""Profile and clean a CSV/TSV/Excel file without changing the original."""
import argparse
import hashlib
import re
import sys
from pathlib import Path

try:
    import pandas as pd
except ImportError:
    sys.exit("ERROR: pandas is not installed. Run: python -m pip install -r requirements.txt")

MISSING = {"", "na", "n/a", "nan", "null", "none", "-", "?"}
THOUSANDS = re.compile(r"^-?\d{1,3}(,\d{3})+(\.\d+)?$")
EXCEL = {".xlsx", ".xlsm"}
TEXT = {".csv": ",", ".tsv": "\t"}


def fail(message):
    sys.exit(f"ERROR: {message}")


def digest(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def load(path, sheet=None):
    """Read every cell as text so IDs such as 007 are not damaged."""
    if not path.is_file():
        fail(f"file not found: {path}")
    suffix = path.suffix.lower()
    options = {"dtype": str, "keep_default_na": False}
    try:
        if suffix in EXCEL:
            df = pd.read_excel(path, sheet_name=sheet or 0, **options)
        elif suffix in TEXT:
            try:
                df = pd.read_csv(path, sep=TEXT[suffix], encoding="utf-8-sig", **options)
            except UnicodeDecodeError:
                df = pd.read_csv(path, sep=TEXT[suffix], encoding="cp1252", **options)
        else:
            fail("supported file types are .csv, .tsv, .xlsx and .xlsm")
    except ImportError:
        fail("openpyxl is not installed. Run: python -m pip install -r requirements.txt")
    except Exception as error:  # show a short message instead of a traceback
        fail(f"could not read {path.name}: {error}")
    df = df.fillna("").astype(str)
    for col in df.columns:
        df[col] = df[col].str.strip()
        df.loc[df[col].str.lower().isin(MISSING), col] = ""
    return df


def plain(value):
    """Write a number exactly, without scientific notation such as 1.65e+06."""
    value = round(float(value), 6)
    return str(int(value)) if value.is_integer() else str(value)


def is_identifier(name):
    name = str(name)
    return bool(
        name.endswith(("ID", "Id"))
        or re.search(r"(^|[_\s-])id($|[_\s-])|phone|mobile|zip|postcode|roll", name, re.I)
    )


def numbers(series):
    """Return numeric values for the non-empty cells (NaN where a cell is not a number)."""
    values = series[series != ""]
    cleaned = values.map(lambda v: v.replace(",", "") if THOUSANDS.match(v) else v)
    result = pd.to_numeric(cleaned, errors="coerce")
    return result.where(result.abs() != float("inf"))


def numeric_columns(df):
    found = {}
    for col in df.columns:
        values = df[col][df[col] != ""]
        if values.empty or values.str.match(r"^0\d+$").any():
            continue  # leading zeros mean a code, not a number
        parsed = numbers(df[col])
        if parsed.notna().mean() >= 0.8:
            found[col] = parsed
    return found


def outliers(parsed):
    """IQR rule: below Q1 - 1.5*IQR or above Q3 + 1.5*IQR."""
    valid = parsed.dropna()
    if len(valid) < 8:
        return valid.iloc[0:0]
    q1, q3 = valid.quantile(0.25), valid.quantile(0.75)
    spread = q3 - q1
    if spread == 0:
        return valid.iloc[0:0]
    return valid[(valid < q1 - 1.5 * spread) | (valid > q3 + 1.5 * spread)]


def profile(df, title):
    numeric = numeric_columns(df)
    print(f"# Data quality profile: {title}")
    print(f"Rows: {len(df)} | Columns: {len(df.columns)} | Duplicate rows: {int(df.duplicated().sum())}")
    print()
    print("| Column | Type | Missing | Invalid | Outliers |")
    print("|---|---|---|---|---|")
    notes = []
    for col in df.columns:
        missing = int((df[col] == "").sum())
        invalid_count, outlier_count = 0, 0
        kind = "identifier" if is_identifier(col) else "text"
        if col in numeric and not is_identifier(col):
            kind = "number"
            parsed = numeric[col]
            bad = df.loc[parsed[parsed.isna()].index, col]
            extreme = outliers(parsed)
            invalid_count, outlier_count = len(bad), len(extreme)
            if invalid_count:
                notes.append(f"Invalid values in '{col}': {', '.join(bad.head(5))}")
            if outlier_count:
                shown = ", ".join(plain(v) for v in extreme.head(5))
                notes.append(f"Outliers in '{col}': {shown}")
        print(f"| {col} | {kind} | {missing} | {invalid_count} | {outlier_count} |")
    if notes:
        print()
        print("\n".join(notes))


def clean(df, args, source):
    out = Path(args.out)
    if out.suffix.lower() not in EXCEL | set(TEXT):
        fail("--out must end in .csv, .tsv, .xlsx or .xlsm")
    if out.resolve() == source.resolve():
        fail("--out is the original file. Choose a new name.")
    if out.exists():
        fail(f"{out} already exists. Choose a new name.")
    before = digest(source)
    changes = ["Trimmed spaces and made missing markers (NA, null, -, ?) empty"]

    if not args.keep_duplicates:
        count = int(df.duplicated().sum())
        df = df.drop_duplicates().reset_index(drop=True)
        changes.append(f"Removed {count} duplicate row(s)")

    numeric = {c: v for c, v in numeric_columns(df).items() if not is_identifier(c)}
    flags = pd.Series([""] * len(df), index=df.index)
    for col, parsed in numeric.items():
        bad = parsed[parsed.isna()].index
        if args.blank_invalid and len(bad):
            df.loc[bad, col] = ""
            changes.append(f"'{col}': emptied {len(bad)} invalid value(s)")
        for row in outliers(parsed).index:
            flags[row] = f"{flags[row]};{col}".lstrip(";")
        if args.fill_median:
            empty = df[col] == ""
            if empty.any() and parsed.notna().any():
                median = plain(parsed.median())
                df.loc[empty, col] = median
                changes.append(f"'{col}': filled {int(empty.sum())} missing value(s) with median {median}")

    if args.flag_outliers:
        name = "outlier_in"
        while name in df.columns:
            name += "_new"
        df[name] = flags
        changes.append(f"Flagged {int((flags != '').sum())} row(s) with outliers in '{name}'")

    out.parent.mkdir(parents=True, exist_ok=True)
    if out.suffix.lower() in EXCEL:
        table = df.copy()
        for col in numeric:
            converted = pd.to_numeric(table[col].replace("", None), errors="coerce")
            if converted.notna().sum() == (table[col] != "").sum():
                table[col] = converted
        table.to_excel(out, index=False)
    else:
        df.to_csv(out, index=False, sep=TEXT[out.suffix.lower()], encoding="utf-8")

    print(f"Saved cleaned copy: {out}")
    print(f"Rows in cleaned copy: {len(df)}")
    for change in changes:
        print(f"- {change}")
    print(f"Original file unchanged: {'yes' if digest(source) == before else 'NO'}")
    print()
    profile(df, out.name)


def main():
    if hasattr(sys.stdout, "reconfigure"):
        sys.stdout.reconfigure(encoding="utf-8", errors="replace")
    parser = argparse.ArgumentParser(description=__doc__)
    commands = parser.add_subparsers(dest="command", required=True)
    for name in ("profile", "clean"):
        sub = commands.add_parser(name)
        sub.add_argument("file")
        sub.add_argument("--sheet")
        if name == "clean":
            sub.add_argument("--out", required=True)
            sub.add_argument("--fill-median", action="store_true")
            sub.add_argument("--blank-invalid", action="store_true")
            sub.add_argument("--flag-outliers", action="store_true")
            sub.add_argument("--keep-duplicates", action="store_true")
    args = parser.parse_args()
    source = Path(args.file)
    df = load(source, args.sheet)
    if args.command == "profile":
        profile(df, source.name)
    else:
        clean(df, args, source)


if __name__ == "__main__":
    main()
