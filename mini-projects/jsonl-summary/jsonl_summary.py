"""Summarize newline-delimited JSON objects without echoing broken rows."""
import argparse
from collections import Counter
import json
import sys


def invalid_constant(_):
    raise ValueError("nonstandard number")


def summary(lines, group=None, top=5, examples=8):
    total = valid = blank = missing = complex_values = 0
    malformed = []
    errors = 0
    counts = Counter()
    for total, line in enumerate(lines, start=1):
        if not line.strip():
            blank += 1
            continue
        try:
            obj = json.loads(line, parse_constant=invalid_constant)
            if not isinstance(obj, dict):
                reason = "not_object"
            else:
                reason = ""
        except (ValueError, RecursionError):
            reason = "invalid_json"
        if reason:
            errors += 1
            if len(malformed) < examples:
                malformed.append({"line": total, "reason": reason})
            continue
        valid += 1
        if group is not None:
            if group not in obj:
                missing += 1
            elif isinstance(obj[group], (list, dict)):
                complex_values += 1
            else:
                key = json.dumps(obj[group], ensure_ascii=False)
                counts[key] += 1
    result = dict(lines=total, valid=valid, blank=blank, invalid=errors, examples=malformed)
    if group is not None:
        result["group"] = dict(field=group, missing=missing, non_scalar=complex_values,
                               distinct=len(counts), top=[{"value":json.loads(k),"count":n}
                                                         for k,n in counts.most_common(top)])
    return result


def main():
    p = argparse.ArgumentParser(description="Сводка и номера повреждённых записей JSONL.")
    p.add_argument("file", help="путь к JSONL в UTF-8")
    p.add_argument("--group", metavar="ПОЛЕ", help="группировка по полю верхнего уровня")
    p.add_argument("--top", type=int, default=5)
    p.add_argument("--examples", type=int, default=8, help="сколько номеров ошибок показать")
    p.add_argument("--strict", action="store_true", help="код 1 при невалидных строках")
    opt = p.parse_args()
    if min(opt.top, opt.examples) < 0:
        p.error("--top и --examples должны быть неотрицательными")
    try:
        with open(opt.file,encoding="utf-8-sig") as src:
            r = summary(src, opt.group, opt.top, opt.examples)
    except (OSError, UnicodeError) as err:
        p.exit(2, f"Ошибка: {err}\n")
    print(json.dumps(r, ensure_ascii=False, indent=2))
    return int(opt.strict and r["invalid"] > 0)


if __name__ == "__main__":
    sys.exit(main())
