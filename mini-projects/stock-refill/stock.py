"""Generate a read-only purchase list in purchase packs from an inventory snapshot."""
import argparse
import csv
import json
import sys
from decimal import Decimal as D, InvalidOperation, ROUND_CEILING

COLUMNS = 'sku name on_hand reserved incoming daily_demand lead_days safety_units pack_size'.split()


def decimal(value, label, whole=False, positive=False):
    try:
        n = D(value)
    except (InvalidOperation, TypeError, ValueError):
        raise ValueError(f"{label}: нужно число") from None
    if not n.is_finite() or n < 0 or n > 10**9 or (positive and n == 0) or (whole and n != n.to_integral_value()):
        raise ValueError(f"{label}: недопустимое значение")
    return n


def plan(file, cover_days):
    if not 1 <= cover_days <= 365:
        raise ValueError("cover-days: от 1 до 365")
    reader = csv.DictReader(file, strict=True)
    if not reader.fieldnames or len(set(reader.fieldnames)) != len(reader.fieldnames) or not set(COLUMNS) <= set(reader.fieldnames):
        raise ValueError("Нужны уникальные заголовки: " + ','.join(COLUMNS))
    orders = []
    seen = set()
    for r in reader:
        if None in r or None in r.values():
            raise ValueError(f"Строка {reader.line_num}: число ячеек не совпадает с заголовком")
        sku, name = r['sku'].strip(), r['name'].strip()
        if not sku or not name or sku in seen:
            raise ValueError(f"Строка {reader.line_num}: пустое название/SKU или повтор SKU")
        seen.add(sku)
        try:
            hand,reserved,incoming,lead,safety,pack = (int(decimal(r[k], k, whole=True, positive=(k=='pack_size')))
                for k in ('on_hand','reserved','incoming','lead_days','safety_units','pack_size'))
            demand = decimal(r['daily_demand'], 'daily_demand')
        except ValueError as e:
            raise ValueError(f"Строка {reader.line_num}: {e}") from None
        available = hand + incoming - reserved
        trigger = lead * demand + safety
        if available > trigger:
            continue
        target = (lead + cover_days) * demand + safety
        packs = max(0, int(((target - available) / pack).to_integral_value(rounding=ROUND_CEILING)))
        if packs:
            orders.append(dict(sku=sku, name=name, available=available, trigger=format(trigger,'f'), packs=packs, units=packs*pack))
    return sorted(orders, key=lambda x:x['sku'])


def main():
    parser = argparse.ArgumentParser(description='Список дозаказа товара в целых упаковках')
    parser.add_argument('csv', help='CSV-снимок в UTF-8 с разделителем-запятой')
    parser.add_argument('--cover-days', type=int, default=7, help='запас после поставки (по умолчанию 7 дней)')
    parser.add_argument('--json', action='store_true', help='машиночитаемый результат')
    args = parser.parse_args()
    try:
        with open(args.csv, encoding='utf-8-sig', newline='') as f:
            orders = plan(f, args.cover_days)
    except (OSError, UnicodeError, csv.Error, ArithmeticError, ValueError) as e:
        print(f"Ошибка: {e}",file=sys.stderr)
        return 2
    if args.json:
        print(json.dumps(orders, ensure_ascii=False, indent=2))
    elif not orders:
        print('Дозаказ не нужен.')
    else:
        for r in orders:
            print(f"{r['sku']} · {r['name']}  |  доступно {r['available']}, порог {r['trigger']}  |  заказать: {r['packs']} уп. ({r['units']} ед.)")
    return 0


if __name__ == '__main__': sys.exit(main())
