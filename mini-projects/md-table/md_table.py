"""Generate GitHub Markdown tables from CSV or TSV, as plain text cells."""
import argparse
import csv
import html
import re
import sys


def cell(value):
    # Escape markup before inserting our own explicit line breaks.
    value = html.escape(value.strip(), quote=False)
    value = re.sub(r"[\\|`*_~\[\]$!:]", lambda m: f"&#{ord(m.group())};", value)
    return "<br>".join(value.splitlines())


def render(stream, delimiter=",", right=()):
    reader = csv.reader(stream, delimiter=delimiter, strict=True)
    names = [h.strip() for h in next(reader, [])]
    if not names or not all(names) or len(names) != len(set(names)):
        raise ValueError("Укажите строку заголовков с непустыми уникальными именами.")
    unknown = set(right) - set(names)
    if unknown:
        raise ValueError("Неизвестный столбец для выравнивания: " + ", ".join(sorted(unknown)))
    def line(values):
        return "| " + " | ".join(values) + " |"
    lines = [line(map(cell, names)), line("---:" if h in right else "---" for h in names)]
    for row in reader:
        if not row:
            continue
        if len(row) != len(names):
            raise ValueError(f"Строка {reader.line_num}: ожидалось {len(names)} полей, получено {len(row)}.")
        lines.append(line(map(cell, row)))
    return "\n".join(lines)


def main():
    p = argparse.ArgumentParser(description="Собрать Markdown-таблицу из CSV/TSV для README.")
    p.add_argument("file", help="входной UTF-8 файл")
    p.add_argument("--delimiter", choices=["comma","semicolon","tab"],default="comma")
    p.add_argument("--right", action="append", default=[], metavar="КОЛОНКА",help="выравнивание вправо; флаг можно повторять")
    args = p.parse_args()
    try:
        with open(args.file, encoding="utf-8-sig", newline="") as src:
            print(render(src, {"comma":",","semicolon":";","tab":"\t"}[args.delimiter], args.right))
    except (OSError,ValueError,csv.Error) as e:
        p.exit(2, f"Ошибка: {e}\n")


if __name__ == "__main__":
    main()
