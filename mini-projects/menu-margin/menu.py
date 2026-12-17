"""Calculate per-dish ingredient cost. No network or third-party packages."""
import argparse
import json
import sys
from decimal import Decimal as D, InvalidOperation, ROUND_HALF_UP, localcontext


def number(value, name, *, positive=False):
    if isinstance(value, bool):
        raise ValueError(f"{name}: ожидается число")
    try:
        n = D(str(value))
    except (ValueError, InvalidOperation):
        raise ValueError(f"{name}: ожидается число") from None
    if not n.is_finite() or n < 0 or (positive and n == 0) or n > D('1e12') or (0 < n < D('0.000001')):
        raise ValueError(f"{name}: недопустимое значение")
    return n


def rounded(n):
    return str(n.quantize(D('0.01'), rounding=ROUND_HALF_UP))


def price_menu(data):
    with localcontext() as ctx:
        # Keep ample headroom when a large package price is divided into small units.
        ctx.prec = 80
        return _price_menu(data)


def _price_menu(data):
    if not isinstance(data, dict) or not isinstance(data.get('dishes'), list) or not data['dishes']:
        raise ValueError("Нужен непустой список dishes")
    results = []
    for dish in data['dishes']:
        if not isinstance(dish, dict):
            raise ValueError("Блюдо должно быть объектом")
        name = dish.get('name')
        if not isinstance(name, str) or not name.strip():
            raise ValueError("Не задано название блюда")
        price = number(dish.get('price'), 'price', positive=True)
        packaging = number(dish.get('packaging', 0), 'packaging')
        parts = dish.get('ingredients')
        if not isinstance(parts, list) or not parts:
            raise ValueError(f"{name}: нужны ingredients")
        cost = D(0)
        for part in parts:
            if not isinstance(part, dict):
                raise ValueError("Ингредиент должен быть объектом")
            unit_price = number(part.get('pack_price'), 'pack_price')
            pack = number(part.get('pack_qty'), 'pack_qty', positive=True)
            usage = number(part.get('used_qty'), 'used_qty', positive=True)
            cost += (usage / pack) * unit_price
        difference = price - cost - packaging
        results.append({'dish': name, 'ingredients': rounded(cost), 'packaging': rounded(packaging),
                        'contribution': rounded(difference), 'food_cost_pct': rounded(cost / price * 100),
                        'margin_pct': rounded(difference / price * 100)})
    return results


def main():
    parser = argparse.ArgumentParser(description="Себестоимость порции и вклад блюда в покрытие расходов")
    parser.add_argument('file', help='JSON меню в UTF-8')
    parser.add_argument('--json', action='store_true', help='вывод для таблиц и скриптов')
    args = parser.parse_args()
    try:
        with open(args.file, encoding='utf-8-sig') as f:
            report = price_menu(json.load(f, parse_float=D))
        if args.json:
            print(json.dumps(report, ensure_ascii=False, indent=2))
        else:
            for r in report:
                print(f"{r['dish']}  |  продукты {r['ingredients']} ₽  +  упаковка {r['packaging']} ₽"
                      f"  |  остаток {r['contribution']} ₽ ({r['margin_pct']}%)  |  food cost {r['food_cost_pct']}%")
    except (OSError, UnicodeError, ValueError, ArithmeticError) as e:
        print(f"Ошибка: {e}", file=sys.stderr)
        return 2
    return 0


if __name__ == '__main__':
    sys.exit(main())
