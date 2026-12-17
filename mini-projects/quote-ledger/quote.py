"""Estimate a fixed-price project from a short JSON specification."""
import argparse
import json
from decimal import Decimal as D, InvalidOperation, ROUND_HALF_UP
from pathlib import Path

CENT = D("0.01")


def number(value, name, maximum, positive=False):
    if not isinstance(value, (str, int, D)) or isinstance(value, bool):
        raise ValueError(f"{name}: ожидается число")
    try:
        n = D(value)
    except InvalidOperation as exc:
        raise ValueError(f"{name}: некорректное число") from exc
    if not n.is_finite() or not (0 <= n <= maximum) or positive and n == 0:
        raise ValueError(f"{name}: значение вне диапазона")
    if n.as_tuple().exponent < -2:
        raise ValueError(f"{name}: допускается не более двух знаков после точки")
    return n


def money(n):
    return n.quantize(CENT, rounding=ROUND_HALF_UP)


def quote(data):
    if not isinstance(data, dict) or set(data) - {"tasks", "costs", "reserve_pct", "deposit_pct"}:
        raise ValueError("Ожидается объект с tasks и необязательными costs, reserve_pct, deposit_pct")
    tasks = data.get("tasks")
    if not isinstance(tasks, list) or not 1 <= len(tasks) <= 100:
        raise ValueError("Нужно от 1 до 100 этапов")
    lines = []
    for i, t in enumerate(tasks, 1):
        if not isinstance(t, dict) or set(t) != {"name", "hours", "rate"}:
            raise ValueError(f"Этап {i}: нужны name, hours и rate")
        name = t["name"]
        if not isinstance(name, str) or not name.strip() or any(not c.isprintable() for c in name):
            raise ValueError(f"Этап {i}: укажите название одной строкой")
        h = number(t["hours"], "hours", 100000, True)
        rate = number(t["rate"], "rate", 10000000)
        lines.append({"name": name.strip(), "amount": str(money(h * rate))})
    labor = sum(D(line["amount"]) for line in lines)
    costs = number(data.get("costs", 0), "costs", 1000000000)
    reserve = money(labor * number(data.get("reserve_pct", 0), "reserve_pct", 100) / 100)
    total = money(labor + costs + reserve)
    deposit = money(total * number(data.get("deposit_pct", 0), "deposit_pct", 100) / 100)
    return dict(currency="RUB", tasks=lines, labor=str(money(labor)), costs=str(money(costs)),
                reserve=str(reserve), total=str(total), deposit=str(deposit), due=str(total-deposit))


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("input", type=Path)
    p.add_argument("--json", action="store_true", help="Вывести разбивку в JSON")
    a = p.parse_args()
    try:
        q = quote(json.loads(a.input.read_text(encoding="utf-8-sig"), parse_float=D))
    except (OSError, UnicodeError, ValueError, InvalidOperation) as exc:
        p.exit(2, f"Ошибка: {exc}\n")
    if a.json:
        print(json.dumps(q, ensure_ascii=False, indent=2))
    else:
        for i in q["tasks"]:
            print(f"{i['name']}: {i['amount']} ₽")
        for field, title in [("labor", "Работа"), ("costs", "Расходы"), ("reserve", "Резерв"), ("total", "Предложение"), ("deposit", "Предоплата"), ("due", "Остаток после предоплаты")]:
            print(f"{title}: {q[field]} ₽")


if __name__ == "__main__":
    main()
