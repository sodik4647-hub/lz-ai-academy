"""Find structural differences between two JSON examples; stdlib only."""
import argparse
import json
from pathlib import Path
import sys
from collections import defaultdict


def reject_constant(token):
    raise ValueError(f"{token} не входит в стандарт JSON")


def unique_keys(pairs):
    obj = {}
    for key, value in pairs:
        if key in obj:
            raise ValueError("Повторяющийся ключ объекта")
        obj[key] = value
    return obj


def load(path):
    return json.loads(Path(path).read_text(encoding="utf-8-sig"), object_pairs_hook=unique_keys,
                      parse_constant=reject_constant)


def shape(data):
    result = defaultdict(set)
    stack = [("$", data)]
    types = {dict:"object", list:"array", str:"string", bool:"boolean",
             int:"number", float:"number", type(None):"null"}
    while stack:
        path, value = stack.pop()
        result[path].add(types[type(value)])
        if isinstance(value, dict):
            stack.extend((path + "[" + json.dumps(k, ensure_ascii=False) + "]", v)
                         for k, v in value.items())
        elif isinstance(value, list):
            stack.extend((path + "[*]", v) for v in value)
    return result


def compare(before, after):
    a, b = shape(before), shape(after)
    return [dict(path=p, change=("added" if p not in a else "removed" if p not in b else "types"),
                 before=sorted(a.get(p, ())), after=sorted(b.get(p, ())))
            for p in sorted(a.keys() | b.keys()) if a.get(p) != b.get(p)]


def main():
    arg = argparse.ArgumentParser(description="Сравнить структуру двух примеров JSON.")
    arg.add_argument("before"); arg.add_argument("after")
    arg.add_argument("--json", action="store_true", help="машиночитаемый diff")
    arg.add_argument("--check", action="store_true", help="код 1 при отличиях")
    opts = arg.parse_args()
    try:
        changes = compare(load(opts.before), load(opts.after))
    except (OSError, ValueError, RecursionError) as err:
        arg.exit(2, f"Ошибка: {err}\n")
    if opts.json:
        print(json.dumps(changes, indent=2, ensure_ascii=False))
    elif not changes:
        print("Структуры совпадают.")
    else:
        for row in changes:
            print(f"{row['change']:7} {row['path']}  {','.join(row['before']) or '∅'} → {','.join(row['after']) or '∅'}")
    return int(opts.check and bool(changes))


if __name__ == "__main__":
    sys.exit(main())
