"""List free appointment starts within a local workday, using elapsed minutes."""
import argparse
import json
import re
import sys
from datetime import datetime, time, date, timedelta, timezone
from zoneinfo import ZoneInfo, ZoneInfoNotFoundError

UTC = timezone.utc


def boundary(day, value, zone):
    if not isinstance(value, str) or not re.fullmatch(r'\d{2}:\d{2}', value):
        raise ValueError('Граница смены должна иметь формат ЧЧ:ММ')
    naive = datetime.combine(day, time.fromisoformat(value))
    # A missing civil time maps back to another wall time; two distinct valid
    # candidates mean the wall time appears twice. Do not silently guess.
    candidates = set()
    for fold in (0, 1):
        instant = naive.replace(tzinfo=zone, fold=fold).astimezone(UTC)
        if instant.astimezone(zone).replace(tzinfo=None) == naive:
            candidates.add(instant)
    if len(candidates) != 1:
        raise ValueError(f'Граница смены {value} отсутствует или неоднозначна из-за перевода часов')
    return candidates.pop()


def instant(value):
    if not isinstance(value, str):
        raise ValueError('Время занятия должно быть строкой ISO со смещением')
    dt = datetime.fromisoformat(value[:-1]+'+00:00' if value.endswith('Z') else value)
    if dt.tzinfo is None:
        raise ValueError(f'Укажите UTC-смещение в {value}')
    return dt.astimezone(UTC)


def free(config, minutes, step, buffer):
    if not all(type(v) is int for v in (minutes,step,buffer)) or not (1 <= minutes <= 1440 and 1 <= step <= 1440 and 0 <= buffer <= 1440):
        raise ValueError('Длительность и шаг: 1..1440, буфер: 0..1440 минут')
    if not isinstance(config, dict) or not all(isinstance(config.get(k),str) for k in ('date','zone','open','close')):
        raise ValueError('Обязательные поля: date, zone, open, close')
    day, zone = date.fromisoformat(config['date']), ZoneInfo(config['zone'])
    lo, hi = (boundary(day,config[k],zone) for k in ('open','close'))
    if hi <= lo:
        raise ValueError('Закрытие должно быть позже открытия в тот же день')
    busy = config.get('busy',[])
    if not isinstance(busy,list):
        raise ValueError('busy должен быть массивом интервалов')
    blocks = []
    for pair in busy:
        if not isinstance(pair,list) or len(pair)!=2:
            raise ValueError('Каждая запись busy — пара [начало, конец]')
        left,right = map(instant,pair)
        if right <= left: raise ValueError('Конец занятия не позже начала')
        blocks.append((left,right+timedelta(minutes=buffer)))
    blocks.sort()
    duration, spacing = timedelta(minutes=minutes), timedelta(minutes=step)
    padding = timedelta(minutes=buffer)
    cursor, i, out = lo, 0, []
    while cursor+duration+padding <= hi:
        while i<len(blocks) and blocks[i][1]<=cursor:
            i += 1
        if i==len(blocks) or blocks[i][0]>=cursor+duration+padding:
            out.append({'start':cursor.astimezone(zone).isoformat(timespec='minutes'),
                        'end':(cursor+duration).astimezone(zone).isoformat(timespec='minutes')})
        cursor += spacing
    return out


def main():
    parser = argparse.ArgumentParser(description='Свободные окна на день без подключения календаря')
    parser.add_argument('file',help='Локальный JSON с расписанием')
    parser.add_argument('--minutes',type=int,default=45,help='длительность встречи (45)')
    parser.add_argument('--step',type=int,default=15,help='сетка возможного старта (15)')
    parser.add_argument('--buffer',type=int,default=0,help='пауза после каждой встречи, включая существующие')
    parser.add_argument('--json',action='store_true',help='полные даты со смещениями UTC')
    args=parser.parse_args()
    try:
        with open(args.file,encoding='utf-8-sig') as f: conf=json.load(f)
        result=free(conf,args.minutes,args.step,args.buffer)
    except (OSError, UnicodeError, ValueError, ZoneInfoNotFoundError, OverflowError) as e:
        print(f'Ошибка: {e}',file=sys.stderr)
        return 2
    if args.json: print(json.dumps(result,ensure_ascii=False,indent=2))
    else:
        print(f"{conf['date']} · {conf['zone']} · вариантов: {len(result)}")
        for r in result: print(f"{r['start'][11:]} → {r['end'][11:]}")
    return 0


if __name__ == '__main__': sys.exit(main())
