#!/usr/bin/env python3
"""Проверка: нет ли постов с датой позже разрешённой.

Причина: в _config.yml стоит `future: false`, Jekyll не публикует посты
с датой позже сегодняшней — статья есть в git, но сайт отдаёт 404.
Посты, подготовленные заранее, помечаются `scheduled: true` и получают
дату не позже завтрашней: их публикует ночная пересборка.

Запускать перед каждым git push (новые партии).
"""
import glob
import re
from datetime import date, timedelta

today = date.today()
tomorrow = today + timedelta(days=1)
bad = []

for f in glob.glob('_posts/*.md'):
    text = open(f).read()
    m = re.search(r'^date:\s*(\d{4})-(\d{2})-(\d{2})', text, re.M)
    if not m:
        continue
    y, mo, d = map(int, m.groups())
    post = date(y, mo, d)
    scheduled = bool(re.search(r'^scheduled:\s*true\s*$', text, re.M))
    limit = tomorrow if scheduled else today
    if post > limit:
        bad.append((f, post.isoformat(), limit.isoformat()))

if bad:
    print(f"ОШИБКА: {len(bad)} постов с датой позже разрешённой (today={today}):")
    for f, post, limit in bad:
        print(f"  {f} -> date {post}, максимум {limit}")
    raise SystemExit(1)
else:
    print(f"OK: все {len(glob.glob('_posts/*.md'))} постов с датой не позже {today} (отложенные — до {tomorrow})")
