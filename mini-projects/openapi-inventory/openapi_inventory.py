"""List declared operations from a local OpenAPI 3 JSON file. Never resolves URLs."""
import argparse
import json
import re
import sys
from pathlib import Path

METHODS = ("get", "post", "put", "patch", "delete", "head", "options", "trace")


def inventory(doc):
    if not isinstance(doc, dict) or not re.fullmatch(r"3\.[01]\.\d+", str(doc.get("openapi", ""))):
        raise ValueError("Нужен JSON OpenAPI 3.0.x или 3.1.x.")
    paths = doc.get("paths")
    if not isinstance(paths, dict):
        raise ValueError("Ожидается объект paths.")
    rows = []
    for path, item in sorted(paths.items()):
        if path.startswith("x-"):
            continue
        if not path.startswith("/") or not isinstance(item, dict):
            raise ValueError("В paths ожидаются ключи /путь и объекты Path Item.")
        if "$ref" in item:
            raise ValueError("Path Item содержит $ref. Сначала соберите paths в единый локальный JSON.")
        for method in METHODS:
            if method not in item:
                continue
            operation = item[method]
            if not isinstance(operation, dict):
                raise ValueError("Описание операции должно быть объектом.")
            tags = operation.get("tags", [])
            summary = operation.get("summary", "")
            op_id = operation.get("operationId", "")
            if not isinstance(tags, list) or not all(isinstance(t, str) for t in tags):
                raise ValueError("tags должен быть списком строк.")
            if not isinstance(summary, str) or not isinstance(op_id, str):
                raise ValueError("summary и operationId должны быть строками.")
            rows.append({"method": method.upper(), "path": path, "operationId": op_id,
                         "tags": tags, "summary": summary})
    return rows


def cell(value):
    # Encode markup and punctuation first; never let a spec supply Markdown or HTML.
    value = " ".join(value.split())
    return "".join(ch if ch.isalnum() or ch == " " or ch in "/-" else f"&#{ord(ch)};" for ch in value) or "—"


def render(rows):
    lines = ["| Метод | Путь | ID | Теги | Назначение |", "|---|---|---|---|---|"]
    for row in rows:
        lines.append("| " + " | ".join(cell(v) for v in (row["method"], row["path"], row["operationId"],
                                                           ", ".join(row["tags"]), row["summary"])) + " |")
    return "\n".join(lines)


def main(argv=None):
    ap = argparse.ArgumentParser(description="Собрать перечень операций локальной OpenAPI-спецификации.")
    ap.add_argument("spec", type=Path)
    ap.add_argument("--method", type=str.lower, choices=METHODS)
    ap.add_argument("--tag", help="точное имя тега")
    ap.add_argument("--json", action="store_true", help="вывод JSON вместо Markdown")
    args = ap.parse_args(argv)
    try:
        with args.spec.open("rb") as f:
            raw = f.read(8 * 1024 * 1024 + 1)
        if len(raw) > 8 * 1024 * 1024:
            raise ValueError("Размер документа больше 8 МиБ.")
        rows = [r for r in inventory(json.loads(raw.decode("utf-8-sig")))
                if (not args.method or r["method"] == args.method.upper())
                and (args.tag is None or args.tag in r["tags"])]
    except (OSError, ValueError, RecursionError) as exc:
        print(f"Не удалось построить перечень: {exc}", file=sys.stderr)
        return 2
    print(json.dumps(rows, ensure_ascii=False, indent=2) if args.json else render(rows))
    return 0


if __name__ == "__main__":
    sys.exit(main())
