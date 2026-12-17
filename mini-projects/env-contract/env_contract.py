"""Compare dotenv keys without logging, expanding or writing values."""
import argparse
import json
import re
import sys
from pathlib import Path

KEY_LINE = re.compile(r"(?:export[ \t]+)?([A-Za-z_][A-Za-z0-9_]*)[ \t]*=(.*)")
LIMIT = 2 * 1024 * 1024


def scan(path, label):
    with path.open("rb") as stream:
        raw = stream.read(LIMIT + 1)
    if len(raw) > LIMIT:
        raise ValueError(f"{label}: больше 2 МиБ")
    try:
        lines = raw.decode("utf-8-sig").splitlines()
    except UnicodeError:
        raise ValueError(f"{label}: нужен UTF-8") from None
    keys = {}
    for number, line in enumerate(lines, 1):
        line = line.strip()
        if not line or line.startswith("#"):
            continue
        match = KEY_LINE.fullmatch(line)
        if not match:
            raise ValueError(f"{label}, строка {number}: ожидается KEY=value")
        key, value = match.groups()
        if key in keys:
            raise ValueError(f"{label}, строка {number}: повтор ключа {key}")
        value = value.strip()
        if value[:1] in {'"', "'"}:
            # One physical line, one quoted value. Do not expand any escapes.
            q = re.escape(value[0])
            closed = re.fullmatch(q + r"((?:\\.|[^" + q + r"\\])*)" + q + r"(?:[ \t]+#.*)?", value)
            if not closed:
                raise ValueError(f"{label}, строка {number}: незакрытая кавычка или лишний текст")
            value = closed[1]
        else:
            value = re.split(r"(?:^|[ \t]+)#", value, maxsplit=1)[0].strip()
        keys[key] = bool(value.strip())
    return keys


def compare(example, actual):
    return {
        "missing": sorted(example.keys() - actual.keys()),
        "empty": sorted(k for k in example.keys() & actual.keys() if not actual[k]),
        "extra": sorted(actual.keys() - example.keys()),
    }


def main(argv=None):
    parser = argparse.ArgumentParser(description="Сравнить имена переменных с шаблоном, не выводя значений.")
    parser.add_argument("example", type=Path)
    parser.add_argument("actual", type=Path)
    parser.add_argument("--strict", action="store_true", help="считать лишние ключи ошибкой")
    parser.add_argument("--json", action="store_true", help="машиночитаемый отчёт")
    args = parser.parse_args(argv)
    try:
        report = compare(scan(args.example, "шаблон"), scan(args.actual, "конфигурация"))
    except OSError:
        print("Не удалось прочитать один из двух файлов.", file=sys.stderr)
        return 2
    except ValueError as exc:
        print(exc, file=sys.stderr)
        return 2
    if args.json:
        print(json.dumps(report, ensure_ascii=False))
    else:
        for key, label in (("missing", "Отсутствуют"), ("empty", "Пусты"), ("extra", "Вне шаблона")):
            print(f"{label}: {', '.join(report[key]) or '—'}")
    return int(bool(report["missing"] or report["empty"] or (args.strict and report["extra"])))


if __name__ == "__main__":
    sys.exit(main())
