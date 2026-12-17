"""Audit a local lead CSV; opt in to a new clean file. No network access."""
import argparse
import csv
import json
import re
import sys
import unicodedata
from collections import Counter


def key(text):
    return " ".join(unicodedata.normalize("NFC", text).split()).casefold()


def sheet_safe(text):
    return "'" + text if text.lstrip().startswith(("=", "+", "-", "@")) else text


def run(args):
    with open(args.input, encoding="utf-8-sig", newline="") as src:
        reader = csv.reader(src, delimiter=args.separator, strict=True)
        headers = next(reader, [])
        cols = [h.strip().lower() for h in headers]
        if len(set(cols)) != len(cols) or not all(c in cols for c in ("company", "city", "email")):
            raise ValueError("Нужны уникальные заголовки company, city и email")
        seen, clean, issues, counts = {}, [], [], Counter()
        for row in reader:
            line = reader.line_num
            counts["input"] += 1
            if len(row) != len(cols):
                reason = "wrong_column_count"
            else:
                row = [v.strip() for v in row]
                company, city, email = (row[cols.index(c)] for c in ("company", "city", "email"))
                if not company or not city:
                    reason = "missing_company_or_city"
                elif len(email) > 254 or not re.fullmatch(r"[^\s@,;]+@[^\s@.,;]+(?:\.[^\s@.,;]+)+", email):
                    reason = "invalid_email"
                else:
                    ident = key(company), key(city), email.casefold()
                    if ident not in seen:
                        seen[ident] = line
                        clean.append([sheet_safe(v) for v in row])
                        counts["kept"] += 1
                        continue
                    reason = "duplicate"
                    counts[reason] += 1
                    issues.append({"line": line, "reason": reason, "first_line": seen[ident]})
                    continue
            counts["invalid"] += 1
            issues.append({"line": line, "reason": reason})
    if args.output:
        with open(args.output, "x", encoding="utf-8-sig", newline="") as target:
            writer = csv.writer(target, delimiter=args.separator)
            writer.writerow([sheet_safe(v.strip()) for v in headers])
            writer.writerows(clean)
    return {k: counts[k] for k in ("input", "kept", "duplicate", "invalid")} | {"issues": issues}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("input", help="CSV в UTF-8")
    parser.add_argument("--output", help="Новый CSV; без параметра только отчёт")
    parser.add_argument("--separator", default=",", choices=[",", ";"])
    args = parser.parse_args()
    try:
        print(json.dumps(run(args), ensure_ascii=False, indent=2))
    except (OSError, UnicodeError, csv.Error, ValueError) as exc:
        parser.exit(2, f"Ошибка: {exc}\n")


if __name__ == "__main__":
    main()
