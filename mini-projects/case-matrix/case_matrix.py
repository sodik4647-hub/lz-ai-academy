"""Generate reproducible pairwise or exhaustive QA checklists, fully offline."""
import argparse
from itertools import combinations, product
import json
from math import prod
from pathlib import Path
import sys

LIMIT = 1024


def label(value):
    return isinstance(value, str) and bool(value.strip()) and len(value) <= 80 and value.isprintable()


def candidates(spec):
    if not isinstance(spec, dict) or set(spec) - {"axes", "exclude"}:
        raise ValueError("Разрешены только axes и exclude.")
    axes = spec.get("axes")
    if not isinstance(axes, dict) or not 1 <= len(axes) <= 8:
        raise ValueError("Укажите 1–8 осей в объекте axes.")
    for name, vals in axes.items():
        if not label(name) or not isinstance(vals, list) or not vals or not all(label(v) for v in vals):
            raise ValueError("Имена осей и варианты: непустые однострочные строки до 80 символов.")
        if len(set(vals)) != len(vals):
            raise ValueError("Варианты одной оси должны быть уникальными.")
    if prod(map(len, axes.values())) > LIMIT:
        raise ValueError(f"До исключений разрешено не больше {LIMIT} комбинаций.")
    excludes = spec.get("exclude", [])
    if not isinstance(excludes, list) or len(excludes) > 64:
        raise ValueError("exclude должен быть списком до 64 условий.")
    names = list(axes)
    rules = []
    for rule in excludes:
        if not isinstance(rule, dict) or not rule:
            raise ValueError("Пустое или некорректное условие исключения.")
        if any(k not in axes or v not in axes[k] for k, v in rule.items()):
            raise ValueError("Неизвестная ось или значение в исключении.")
        rules.append([(names.index(k), v) for k, v in rule.items()])
    possible = [row for row in product(*axes.values())
                if not any(all(row[i] == v for i, v in rule) for rule in rules)]
    if not possible:
        raise ValueError("Исключения удалили все сценарии.")
    return names, possible


def points(row):
    # For one axis cover each individual value; otherwise cover each tuple of two axes and their values.
    if len(row) == 1:
        return {(0, row[0])}
    return {(i, row[i], j, row[j]) for i, j in combinations(range(len(row)), 2)}


def select_pairwise(rows):
    coverage = [points(r) for r in rows]
    remain = set().union(*coverage)
    result = []
    while remain:
        # max resolves ties in input order: reproducible checklists and stable diffs.
        winner = max(range(len(rows)), key=lambda idx: len(coverage[idx] & remain))
        result.append(rows[winner])
        remain -= coverage[winner]
    return result


def cell(s):
    return "".join(ch if ch.isalnum() or ch in " /-" else f"&#{ord(ch)};" for ch in s)


def render(names, selected):
    lines = ["| ID | " + " | ".join(map(cell, names)) + " | Результат |",
             "|" + "---|"*(len(names)+2)]
    for n, row in enumerate(selected, 1):
        lines.append(f"| T{n:03} | " + " | ".join(map(cell, row)) + " | |")
    return "\n".join(lines)


def main(argv=None):
    parser = argparse.ArgumentParser(description="Собрать матрицу QA по осям и исключениям из JSON.")
    parser.add_argument("spec", type=Path)
    parser.add_argument("--all", action="store_true", help="все допустимые комбинации вместо попарного покрытия")
    parser.add_argument("--json", action="store_true", help="отчёт JSON вместо таблицы")
    args = parser.parse_args(argv)
    try:
        with args.spec.open("rb") as f:
            raw = f.read(128 * 1024 + 1)
        if len(raw) > 128 * 1024:
            raise ValueError("Файл больше 128 КиБ.")
        names, possible = candidates(json.loads(raw.decode("utf-8-sig")))
        selected = possible if args.all else select_pairwise(possible)
        if args.json:
            print(json.dumps({"mode": "all" if args.all else "pairwise", "feasible": len(possible),
                              "selected": len(selected), "cases": [dict(zip(names, row)) for row in selected]},
                             ensure_ascii=False, indent=2))
        else:
            print(f"Режим: {'все комбинации' if args.all else 'попарное покрытие'}. "
                  f"Сценариев: {len(selected)} из {len(possible)} допустимых.\n")
            print(render(names, selected))
    except (ValueError, OSError, RecursionError) as exc:
        print(f"Ошибка матрицы: {exc}", file=sys.stderr)
        return 2
    return 0


if __name__ == "__main__":
    sys.exit(main())
