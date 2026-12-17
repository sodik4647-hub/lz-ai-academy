"""Turn a structured client brief into an honest Markdown handoff."""
import argparse
import json
import re
import sys
from pathlib import Path


def scalar(value, path, required=True):
    if not isinstance(value, str) or (required and not value.strip()):
        raise ValueError(f"{path}: нужна непустая строка")
    # Keep user-supplied values on one line and escape Markdown and raw HTML.
    v = " ".join(value.split()).replace("&", "&amp;").replace("<", "&lt;").replace(">", "&gt;")
    return re.sub(r"([\\`*_{}\[\]()#+.!|~\-])", r"\\\1", v)


def array(value, path):
    if not isinstance(value, list):
        raise ValueError(f"{path}: нужен массив")
    return value


def sequence(items, path):
    return [scalar(x, f"{path}[{i}]") for i, x in enumerate(array(items, path))]


def build(data):
    if not isinstance(data, dict):
        raise ValueError("Корень JSON должен быть объектом")
    names = {"project", "audience", "problem", "deliverables", "out_of_scope", "open_questions", "deadline"}
    unknown = set(data) - names
    if unknown:
        raise ValueError("Неизвестные поля: " + ", ".join(sorted(unknown)))
    project, audience, problem = (scalar(data.get(k), k) for k in ("project", "audience", "problem"))
    deliverables = array(data.get("deliverables"), "deliverables")
    if not deliverables:
        raise ValueError("Укажите хотя бы один результат работы")
    lines = [f"# Бриф: {project}", "", f"**Для кого:** {audience}", "", f"**Задача:** {problem}",
             "", "## Результат и приёмка", ""]
    missing = []
    for i, item in enumerate(deliverables, 1):
        if not isinstance(item, dict) or set(item) - {"name", "acceptance"}:
            raise ValueError(f"deliverables[{i-1}]: допустимы только name и acceptance")
        name = scalar(item.get("name"), f"deliverables[{i-1}].name")
        criterion = item.get("acceptance")
        if criterion is None or criterion == "":
            missing.append(f"Как проверить результат «{name}»?")
            criterion = "Нужно согласовать критерий."
        else:
            criterion = scalar(criterion, f"deliverables[{i-1}].acceptance")
        lines.extend([f"{i}. **{name}**", f"   - Приёмка: {criterion}"])
    excluded = sequence(data.get("out_of_scope", []), "out_of_scope")
    lines += ["", "## За рамками работы", ""] + (["- " + x for x in excluded] or ["Не указано."])
    deadline = data.get("deadline")
    if deadline is None or deadline == "":
        when = "Не согласован."
        missing.append("Какой срок согласован?")
    else:
        when = scalar(deadline, "deadline")
    questions = list(dict.fromkeys(sequence(data.get("open_questions", []), "open_questions") + missing))
    lines += ["", "## Срок", "", when, "", "## Открытые вопросы", ""]
    lines += (["- [ ] " + q for q in questions] or ["Открытые вопросы не указаны."])
    return "\n".join(lines)+"\n", len(questions)


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("input", type=Path)
    p.add_argument("--out", type=Path, help="Новый файл .md; без этого вывод в терминал")
    p.add_argument("--check", action="store_true", help="Только проверить, без создания файла")
    a = p.parse_args()
    if a.check and a.out:
        p.error("--check и --out несовместимы")
    try:
        md, count = build(json.loads(a.input.read_text(encoding="utf-8-sig")))
        if a.check:
            print(f"Структура верна. Открытых вопросов: {count}.")
        elif a.out:
            with a.out.open("x", encoding="utf-8") as f:
                f.write(md)
        else:
            sys.stdout.write(md)
    except (OSError, UnicodeError, ValueError) as exc:
        p.exit(2, f"Ошибка: {exc}\n")


if __name__ == "__main__":
    main()
