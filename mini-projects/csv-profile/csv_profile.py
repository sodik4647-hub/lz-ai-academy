"""Profile a UTF-8 CSV without sending data anywhere."""
import argparse
from collections import Counter
import csv
from datetime import date
import json
import re
import sys


def kind(s):
    if s.casefold() in {"true", "false"}:
        return "boolean"
    if re.fullmatch(r"[+-]?(0|[1-9][0-9]*)", s):
        return "integer"
    if re.fullmatch(r"[+-]?(0|[1-9][0-9]*)\.[0-9]+", s):
        return "number"
    if re.fullmatch(r"\d{4}-\d{2}-\d{2}", s):
        try:
            date.fromisoformat(s)
            return "date"
        except ValueError:
            pass
    return "text"


def profile(stream, delimiter=",", top=3):
    reader = csv.reader(stream, delimiter=delimiter, strict=True)
    names = [name.strip() for name in next(reader, [])]
    if not names or not all(names) or len(names) != len(set(names)):
        raise ValueError("Нужны непустые уникальные имена столбцов.")
    counters = [Counter() for _ in names]
    blanks = [0] * len(names)
    rows = 0
    for row in reader:
        if not row:
            continue
        if len(row) != len(names):
            raise ValueError(f"Строка {reader.line_num}: ожидалось {len(names)} полей, получено {len(row)}.")
        rows += 1
        for i, cell in enumerate(row):
            value = cell.strip()
            if value:
                counters[i][value] += 1
            else:
                blanks[i] += 1
    columns = []
    for name, counts, empty in zip(names, counters, blanks):
        kinds = {kind(v) for v in counts}
        inferred = ("empty" if not kinds else next(iter(kinds)) if len(kinds) == 1
                    else "number" if kinds <= {"number", "integer"} else "mixed")
        columns.append(dict(name=name, type=inferred, blank=empty, unique=len(counts),
                            top=[{"value":v,"count":n} for v,n in counts.most_common(top)]))
    return {"rows": rows, "columns": columns}


def main():
    p = argparse.ArgumentParser(description="Проверьте CSV перед импортом: пропуски, типы и частые значения.")
    p.add_argument("file", help="путь к CSV в UTF-8")
    p.add_argument("--delimiter", choices=["comma", "semicolon", "tab"], default="comma")
    p.add_argument("--top", type=int, default=3, help="сколько значений показать; 0 скрывает значения")
    p.add_argument("--json", action="store_true", help="машиночитаемый отчёт")
    args = p.parse_args()
    if args.top < 0:
        p.error("--top должен быть неотрицательным")
    try:
        with open(args.file, encoding="utf-8-sig", newline="") as f:
            report = profile(f, {"comma":",","semicolon":";","tab":"\t"}[args.delimiter], args.top)
    except (OSError, UnicodeError, csv.Error, ValueError) as err:
        p.exit(2, f"Ошибка: {err}\n")
    if args.json:
        print(json.dumps(report, ensure_ascii=False, indent=2))
    else:
        print(f"Строк: {report['rows']} · столбцов: {len(report['columns'])}")
        for c in report["columns"]:
            print(f"{json.dumps(c['name'],ensure_ascii=False)} [{c['type']}]  пусто: {c['blank']}  различных: {c['unique']}")
            if c["top"]:
                print("  " + ", ".join(f"{json.dumps(v['value'],ensure_ascii=False)} × {v['count']}" for v in c["top"]))


if __name__ == "__main__":
    main()
