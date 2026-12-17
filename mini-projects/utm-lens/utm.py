"""Compose or inspect UTM tags locally."""
import argparse
import json
from urllib.parse import parse_qsl, urlencode, urlsplit, urlunsplit

FIELDS = ("source", "medium", "campaign", "content", "term")


def parts(url):
    if any(ord(x) < 33 or ord(x) == 127 for x in url) or "\\" in url:
        raise ValueError("URL содержит пробел или недопустимый символ")
    parsed = urlsplit(url)
    if parsed.scheme not in ("http", "https") or not parsed.hostname or parsed.username is not None or parsed.password is not None:
        raise ValueError("Нужен абсолютный HTTP(S) URL без логина и пароля")
    parsed.port  # проверяет диапазон и формат порта
    return parsed, parse_qsl(parsed.query, keep_blank_values=True, max_num_fields=1000)


def compose(url, tags):
    parsed, pairs = parts(url)
    keep = [(k, v) for k, v in pairs if k.casefold() not in {"utm_" + name for name in FIELDS}]
    for name in FIELDS:
        value = (tags.get(name) or "").strip()
        if not value and name in FIELDS[:3]:
            raise ValueError(f"Метка {name} не может быть пустой")
        if value:
            keep.append(("utm_" + name, value))
    return urlunsplit(parsed._replace(query=urlencode(keep)))


def inspect_url(url):
    _, pairs = parts(url)
    grouped = {k: [] for k in FIELDS}
    for k, v in pairs:
        k = k.casefold()
        if k.startswith("utm_") and k[4:] in grouped:
            grouped[k[4:]].append(v)
    return {"tags": grouped,
            "missing": [k for k in FIELDS[:3] if not any(v.strip() for v in grouped[k])],
            "repeated": [k for k, vs in grouped.items() if len(vs) > 1]}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    subs = parser.add_subparsers(dest="action", required=True)
    b = subs.add_parser("build", help="Собрать ссылку")
    b.add_argument("url")
    for f in FIELDS:
        b.add_argument("--"+f, required=f in FIELDS[:3])
    s = subs.add_parser("inspect", help="Проверить метки без открытия сайта")
    s.add_argument("url")
    args = parser.parse_args()
    try:
        if args.action == "build":
            print(compose(args.url, vars(args)))
        else:
            print(json.dumps(inspect_url(args.url), ensure_ascii=False, indent=2))
    except ValueError as exc:
        parser.exit(2, f"Ошибка: {exc}\n")


if __name__ == "__main__":
    main()
