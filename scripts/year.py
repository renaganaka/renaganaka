#!/usr/bin/env python3
"""Год в Бишкеке: картинка в шапке профиля, нарисованная из данных GitHub.

Город. Дом это месяц, окно это день. В дни с вкладами в окне горит свет: чем
больше вкладов, тем ярче. Текущий месяц ещё строится, поэтому над ним кран.
Горы. Пик это неделя, высота это число вкладов. Ближний хребет показывает
последние 12 месяцев, дальний предыдущие.
Снег, деревья, фаза луны и ёлка на площади зависят от сегодняшней даты.

    GITHUB_TOKEN=... python3 scripts/year.py
    python3 scripts/year.py --days days.json --today 2026-07-10    # проверка
"""
import argparse
import json
import math
import os
import urllib.request
from calendar import monthrange
from datetime import date, datetime, timedelta, timezone
from pathlib import Path
from random import Random

from kit import box, cat, gradient, line, n, save, text

LOGIN = os.environ.get("GITHUB_REPOSITORY_OWNER", "renaganaka")
NAME, ROLE = "Rashid Agalykov", "Fullstack developer in Bishkek"
BISHKEK = timezone(timedelta(hours=6))

W, H, GROUND = 846, 486, 436
LEFT, RIGHT = 60, 28                    # слева площадь с флагом, справа кран
SLOT = (W - LEFT - RIGHT) / 12          # место под один месяц
SUMMIT = 188                            # высота самой большой горы

NIGHT = dict(
    sky=["#0a0d26", "#1b1c4d", "#463671", "#8c5288", "#e88f8c"],
    title="#ffffff", sub="#d3cbf2", note="#ffd9d6",
    far=["#7a5c97", "#a0688f"], far_snow=["#ffd3d0", "#cf98b8"], far_shade="#4a3b7c",
    near=["#3a3470", "#5a4179"], near_snow=["#ffe9df", "#eaa9b9"], near_shade="#1c1c50",
    haze="#e88f8c", hill="#27254f", back="#1f1f4d",
    walls=["#171940", "#1c1e49", "#13153a"], edge="#383b72",
    dark="#2c3064", lit=["#80593a", "#c48b45", "#f5ba57", "#ffe7a6"], glow=0.6,
    road="#0d0f2d", curb="#33366c", lane="#3d4080", label="#a7a3d6", snow="#eeecff",
    leaves={"spring": "#e79bbd", "summer": "#2f6b5b", "autumn": "#d08a3c", "winter": "#45457a"},
)
DAY = dict(
    sky=["#b4ceff", "#d8e2ff", "#f1e6f6", "#ffe3dc", "#ffd0b4"],
    title="#1c1946", sub="#4b4685", note="#5d5590",
    far=["#a7aee2", "#c9c6ea"], far_snow=["#ffffff", "#f1f1ff"], far_shade="#8a92d2",
    near=["#7a82c8", "#a4a3d8"], near_snow=["#ffffff", "#e9edff"], near_shade="#5058a4",
    haze="#ffdccf", hill="#9ea3d6", back="#bfc2e6",
    walls=["#fdfbff", "#f4f1fc", "#ebe7f8"], edge="#c9c4e4",
    dark="#c5cbea", lit=["#fbdf9c", "#f8b94a", "#f0861c", "#dc4c0c"], glow=0,
    road="#d9d5ee", curb="#b7b2d9", lane="#f7f5ff", label="#645f9a", snow="#ffffff",
    leaves={"spring": "#f0a3c3", "summer": "#5aa37f", "autumn": "#e0983f", "winter": "#a09cc8"},
)

# Архитектура закреплена за номером месяца: (окон в ряду, этажей)
SLAB, BLOCK, TOWER = (6, 5), (5, 6), (3, 10)
PLANS = {1: BLOCK, 2: (4, 7), 3: TOWER, 4: SLAB, 5: BLOCK, 6: TOWER,
         7: SLAB, 8: TOWER, 9: BLOCK, 10: SLAB, 11: TOWER, 12: BLOCK}
WINDOW, STEP, PAD, LOBBY = (6, 7), (9.2, 11.6), 5.5, 14
# На какой высоте лежит снег в горах: зимой низко, к августу у самых вершин
SNOW = [-30, -30, 14, 40, 64, 86, 102, 106, 90, 62, 34, -30]
LEVELS = ["NONE", "FIRST_QUARTILE", "SECOND_QUARTILE", "THIRD_QUARTILE", "FOURTH_QUARTILE"]


# ---------------------------------------------------------------- данные

def fetch(since, until):
    """Вклады по дням: {дата: (сколько, уровень 0..4)}. За раз GitHub отдаёт не больше года."""
    query = """query($login:String!,$a:DateTime!,$b:DateTime!){user(login:$login){
      contributionsCollection(from:$a,to:$b){contributionCalendar{weeks{contributionDays{
        date contributionCount contributionLevel}}}}}}"""
    body = {"query": query, "variables": {"login": LOGIN, "a": f"{since}T00:00:00Z", "b": f"{until}T23:59:59Z"}}
    request = urllib.request.Request(
        "https://api.github.com/graphql", json.dumps(body).encode(),
        {"Authorization": f"Bearer {os.environ['GITHUB_TOKEN']}", "Content-Type": "application/json"})
    with urllib.request.urlopen(request, timeout=30) as response:
        answer = json.load(response)
    if answer.get("errors"):
        raise SystemExit(f"GitHub ответил ошибкой: {answer['errors']}")
    weeks = answer["data"]["user"]["contributionsCollection"]["contributionCalendar"]["weeks"]
    return {date.fromisoformat(d["date"]): (d["contributionCount"], LEVELS.index(d["contributionLevel"]))
            for week in weeks for d in week["contributionDays"]}


def last_months(today):
    """Двенадцать месяцев, последний из них текущий."""
    first = today.year * 12 + today.month - 12
    return [((first + i) // 12, (first + i) % 12 + 1) for i in range(12)]


def place(day, months):
    """Где день стоит по горизонтали: своя колонка у каждого месяца."""
    index = months.index((day.year, day.month))
    return LEFT + SLOT * (index + (day.day - 0.5) / monthrange(day.year, day.month)[1])


def weekly(days, months, back=0):
    """Недели с понедельника: [(x, вкладов, понедельник)]. back=1 берёт прошлый год."""
    weeks = {}
    for day, (count, _) in sorted(days.items()):
        if (day.year + back, day.month) in months:
            shown = day.replace(year=day.year + back, day=min(day.day, monthrange(day.year + back, day.month)[1]))
            week = weeks.setdefault(day - timedelta(day.weekday()), [[], 0])
            week[0].append(place(shown, months))
            week[1] += count
    return [(sum(xs) / len(xs), count, monday) for monday, (xs, count) in weeks.items()]


# ---------------------------------------------------------------- горы

def ridge(weeks, top, base, layer):
    """Силуэт хребта: вершины стоят на данных, склоны между ними неровные, как у настоящих гор."""
    raw = [(x, SUMMIT * (count / top) ** 0.62, str(monday)) for x, count, monday in weeks]
    raw = [(-40, raw[0][1] * 0.7, "west"), *raw, (W + 40, raw[-1][1] * 0.5, "east")]
    peaks = [(x, max(h - 2.1 * abs(x - x2) for x2, h, _ in raw), key) for x, _, key in raw]
    points, tops = [], []
    for (x1, h1, key), (x2, h2, _) in zip(peaks, peaks[1:]):
        rng, part = Random(f"{layer} {key}"), [(x1, h1), (x2, h2)]
        for rough in (0.34, 0.26, 0.2):
            finer = [part[0]]
            for (ax, ah), (bx, bh) in zip(part, part[1:]):
                finer += [(ax + (bx - ax) * rng.uniform(0.36, 0.64),
                           max(0, (ah + bh) / 2 + rng.uniform(-rough, rough) * min(bx - ax, 15))), (bx, bh)]
            part = finer
        points += part[:-1]
    points = [(x, base - h) for x, h in points + [peaks[-1][:2]]]
    for i in range(1, len(peaks) - 1):
        if peaks[i][1] > max(peaks[i - 1][1], peaks[i + 1][1], 14):
            tops.append(i)
    return points, peaks, tops


def spine(x, y, base, lean, rng):
    """Ломаная линия от точки на гребне вниз до подножия."""
    points, side = [(x, y)], 1
    while y < base + 30:
        step = rng.uniform(6, 13)
        x, y, side = x + side * rng.uniform(1.5, 5) + lean * step, y + step, -side
        points.append((x, y))
    return points


def rib(x, y, base, lean, rng):
    """Ребро склона: клин, который сходит на нет."""
    depth, width = (base - y) * rng.uniform(0.4, 0.75), rng.uniform(4, 9)
    steps, left, right = max(3, int(depth / 9)), [(x, y)], []
    for i in range(1, steps + 1):
        x += lean * depth / steps + (-1) ** i * rng.uniform(0.6, 2.6)
        left.append((x, y + depth * i / steps))
        right.append((x + width * (1 - i / steps) * rng.uniform(0.7, 1.2), y + depth * i / steps - rng.uniform(0, 3)))
    return left + right[::-1]


def mountains(name, points, peaks, tops, base, body, snow, shade, snowline):
    """Хребет: порода, снег, тень на левых склонах (свет справа)."""
    seams, shadows, glints = {}, [], []
    for j, i in enumerate(tops):                             # дно долины перед каждой вершиной
        start = tops[j - 1] if j else 0
        seams[i] = min(range(start, i), key=lambda k: peaks[k][1])
    for i in tops:
        x, h, key = peaks[i]
        west, west_h, west_key = peaks[seams[i]]
        shadows.append(line([
            *spine(x, base - h, base, Random(f"{name} lean {key}").uniform(-0.02, 0.26), Random(f"{name} top {key}")),
            *reversed(spine(west, base - west_h, base, 0.1, Random(f"{name} low {west_key}"))),
            *[p for p in points if west <= p[0] <= x]], close=True))
        for k in range(seams[i] + 1, i):                     # недели на тёмном склоне
            if peaks[k][1] > 26:
                rng = Random(f"{name} rib {peaks[k][2]}")
                glints.append(line(rib(peaks[k][0], base - peaks[k][1], base, rng.uniform(-0.05, 0.22), rng), close=True))
    for k in range(1, len(peaks) - 1):                       # недели на светлом склоне
        if peaks[k][1] > 26 and k not in tops and peaks[k - 1][1] > peaks[k][1]:
            rng = Random(f"{name} rib {peaks[k][2]}")
            shadows.append(line(rib(peaks[k][0], base - peaks[k][1], base, rng.uniform(-0.08, 0.2), rng), close=True))

    rng, edge, x = Random(name), [], -40
    while x < W + 40:                                        # край снега с языками разной длины
        edge.append((x, base - snowline + rng.gauss(0, 5)))
        edge.append((x + rng.uniform(2, 5), base - snowline + abs(rng.gauss(0, 13))))
        x += rng.uniform(6, 17)
    shape = line([(-40, base + 40), *points, (W + 40, base + 40)], close=True)
    crest = min(y for _, y in points)
    span = f'gradientUnits="userSpaceOnUse" x1="0" x2="0" y1="{n(crest)}" y2="{base}"'
    return (f'<clipPath id="{name}"><path d="{shape}"/></clipPath>'
            + gradient(name + "B", [(0, body[0], 1), (1, body[1], 1)], units=span)
            + gradient(name + "S", [(0, snow[0], 1), (1, snow[1], 1)], units=span)
            + gradient(name + "D", [(0, shade, 0.88), (0.7, shade, 0.6), (1, shade, 0.2)], units=span)
            + f'<g clip-path="url(#{name})"><path fill="url(#{name}B)" d="{shape}"/>'
            + f'<path fill="url(#{name}S)" d="{line([(-40, 0), *edge, (W + 40, 0)], close=True)}"/>'
            + f'<path fill="url(#{name}D)" d="{"".join(shadows)}"/>'
            + f'<path fill="{snow[0]}" opacity=".2" d="{"".join(glints)}"/></g>')


# ---------------------------------------------------------------- небо

def moon(today, x, y, r):
    """Луна в сегодняшней фазе. Точка отсчёта: новолуние 6 января 2000 года."""
    age = ((datetime(today.year, today.month, today.day, 16, tzinfo=timezone.utc)
            - datetime(2000, 1, 6, 18, 14, tzinfo=timezone.utc)).total_seconds() / 86400) % 29.530588853
    phase = age / 29.530588853
    bulge = math.cos(2 * math.pi * phase)
    waxing = phase < 0.5
    limb, edge = (1, 0 if bulge > 0 else 1) if waxing else (0, 1 if bulge > 0 else 0)
    lit = f"M0 {-r}A{r} {r} 0 0 {limb} 0 {r}A{n(abs(bulge) * r)} {r} 0 0 {edge} 0 {-r}Z"
    return (f'<g transform="translate({x} {y}) rotate(-18)"><circle r="{r * 3.4:g}" fill="url(#halo)"/>'
            f'<circle r="{r}" fill="#3b3670" opacity=".75"/><path fill="#fff4dc" d="{lit}"/>'
            f'<clipPath id="lit"><path d="{lit}"/></clipPath><g fill="#e3cfc0" opacity=".5" clip-path="url(#lit)"><circle cx="-5" cy="-4" r="3.4"/><circle cx="4" cy="5" r="4.4"/>'
            f'<circle cx="6" cy="-6" r="2"/></g></g>')


def sky(c, night, today):
    out = [f'<rect width="{W}" height="{H}" fill="url(#sky)"/>']
    if night:
        rng = Random("stars")
        stars = [(rng.uniform(8, W - 8), 250 * rng.random() ** 1.5, rng.choice([0.6, 0.7, 0.8, 1.1])) for _ in range(120)]
        for i in range(6):
            dots = "".join(f'<circle cx="{n(x)}" cy="{n(y)}" r="{r}"/>' for x, y, r in stars[i::6])
            out.append(f'<g fill="#fff" class="star" style="animation-delay:{-i * 0.8:g}s">{dots}</g>')
        out.append('<path class="shoot" d="M596 34l58 20" stroke="url(#tail)" stroke-width="1.6" stroke-linecap="round"/>')
        out.append(moon(today, 752, 78, 19))
    else:
        out.append('<circle cx="742" cy="92" r="92" fill="url(#halo)"/><circle cx="742" cy="92" r="21" fill="#fff6d8"/>')
        cloud = ("M0 0h58a9 9 0 0 0 1-18 14 14 0 0 0-23-9 17 17 0 0 0-31 7A10.500 10.5 0 0 0 0 0z")
        for x, y, size, alpha in ((622, 54, 1.05, 0.9), (640, 150, 0.8, 0.65), (170, 176, 0.9, 0.6)):
            out.append(f'<g class="drift"><path fill="#fff" opacity="{alpha}" transform="translate({x} {y}) scale({size})" d="{cloud}"/></g>')
    return "".join(out)


# ---------------------------------------------------------------- город

def house(index, year, month, days, today, c, winter, night):
    """Дом-месяц. Дни идут снизу вверх, 31-е число живёт в пентхаусе."""
    cols, rows = PLANS[month]
    length = monthrange(year, month)[1]
    current = (year, month) == (today.year, today.month)
    built = today.day if current else length
    width = cols * STEP[0] - (STEP[0] - WINDOW[0]) + 2 * PAD
    x = LEFT + SLOT * index + (SLOT - width) / 2
    floors = min(rows, math.ceil(built / cols))
    roof = GROUND - LOBBY - floors * STEP[1] - (0 if floors < rows else 2)
    full = GROUND - LOBBY - rows * STEP[1] - 2
    attic = length > cols * rows
    out = []

    def spot(day):
        if day > cols * rows:
            return x + width / 2 - 3, full - 11
        return x + PAD + (day - 1) % cols * STEP[0], GROUND - LOBBY - WINDOW[1] - (day - 1) // cols * STEP[1]

    # стены и крыша
    if attic and built == length:
        out.append(f'<path fill="{c["walls"][index % 3]}" stroke="{c["edge"]}" stroke-width=".7" d="{box(x + width / 2 - 8, full - 15, 16, 16)}"/>')
    out.append(f'<path fill="{c["walls"][index % 3]}" stroke="{c["edge"]}" stroke-width=".7" d="{box(x, roof, width, GROUND - roof)}"/>')
    if rows == 10 and built == length:                       # антенна на башне
        ax = x + (6 if attic else width / 2)
        out.append(f'<path stroke="{c["edge"]}" stroke-width="1.2" d="M{n(ax)} {n(roof)}v-20m-4 7h8m-6-4h4"/>'
                   f'<circle class="blink" cx="{n(ax)}" cy="{n(roof - 21)}" r="1.5" fill="#ff5d5d"/>')
    if rows == 5 and built == length:                        # бак и вентиляция на длинном доме
        out.append(f'<path fill="{c["edge"]}" d="{box(x + 7, roof - 6, 9, 6)}{box(x + width - 15, roof - 4, 5, 4)}{box(x + width - 9, roof - 4, 5, 4)}"/>')
    if winter and built == length:
        cap = [(x - 1, roof + 0.6, width + 2)] + ([(x + width / 2 - 9, full - 14.6, 18)] if attic else [])
        out.append(f'<path fill="{c["snow"]}" d="' + "".join(
            f"M{n(a)} {n(b)}q0-3.4 3.4-3.4h{n(w - 6.8)}q3.400 0 3.4 3.4z" for a, b, w in cap) + '"/>')
    out.append(f'<path fill="{c["edge"]}" d="{box(x + width / 2 - 3.5, GROUND - 9, 7, 9)}{box(x + width / 2 - 6, GROUND - 11, 12, 1.4)}"/>')

    # окна
    dark, lit, today_box = [], {}, ""
    for day in range(1, built + 1):
        wx, wy = spot(day)
        level = days.get(date(year, month, day), (0, 0))[1]
        if level:
            lit.setdefault((level, Random(f"{year}{month}{day}").randrange(2)), []).append(box(wx, wy, *WINDOW))
        else:
            dark.append(box(wx, wy, *WINDOW))
        if current and day == today.day:
            today_box = f'<path class="pulse" fill="none" stroke="{c["lit"][2]}" stroke-width="1.1" d="{box(wx - 1.6, wy - 1.6, WINDOW[0] + 3.2, WINDOW[1] + 3.2)}"/>'
    out.append(f'<path fill="{c["dark"]}" d="{"".join(dark)}"/>')
    glow = []
    for (level, wave), cells in sorted(lit.items()):
        delay = 0.5 + index * 0.2 + wave * 0.28 + level * 0.05
        out.append(f'<path class="on" style="animation-delay:{delay:.2f}s" fill="{c["lit"][level - 1]}" d="{"".join(cells)}"/>')
        if level > 1:
            glow += cells
    out.append(today_box)
    if index == 3:
        out.append(cat(x + width * 0.72, roof - (2.6 if winter else 0), 1.1, "none" if night else c["edge"]))

    if current and built < length:
        out.append(crane(x, width, roof, full, floors, built, cols, rows, attic, c))
    return "".join(out), glow, x + width / 2


def crane(x, width, roof, full, floors, built, cols, rows, attic, c):
    """Стройка: проёмы недостроенного этажа, контур будущих этажей и кран."""
    out = []
    gaps = [box(x + PAD + i * STEP[0], roof + 4.6, *WINDOW) for i in range((built - 1) % cols + 1, cols)] if floors < rows or built < cols * rows else []
    out.append(f'<path fill="none" stroke="{c["edge"]}" stroke-width=".8" d="{"".join(gaps)}"/>')
    plan = full - (15 if attic else 0)
    if roof > full + 4:
        out.append(f'<path fill="none" stroke="{c["label"]}" stroke-width=".8" stroke-dasharray="2.5 3" opacity=".6" d="{box(x, full, width, roof - full)}"/>')
    mast, top = x + width + 6, plan - 40
    lattice = "".join(f"M{n(mast - 2)} {n(y)}l4 {n(5)}m0 0l-4 {n(5)}" for y in [top + i * 10 for i in range(int((GROUND - top) / 10))])
    boom = "".join(f"l-5.5-5l-5.5 5" for _ in range(6))
    out.append(f'<g stroke="{c["lit"][2]}" fill="none" stroke-width="1"><path d="M{n(mast - 2)} {GROUND}V{n(top)}M{n(mast + 2)} {GROUND}V{n(top)}"/>'
               f'<path stroke-width=".7" d="{lattice}"/><path d="M{n(mast + 15)} {n(top)}H{n(mast - 68)}M{n(mast)} {n(top)}V{n(top - 13)}L{n(mast - 60)} {n(top)}M{n(mast)} {n(top - 13)}L{n(mast + 13)} {n(top)}"/>'
               f'<path stroke-width=".6" d="M{n(mast - 2)} {n(top)}{boom}"/></g>'
               f'<path fill="{c["lit"][2]}" d="{box(mast + 8, top, 7, 6)}"/>'
               f'<circle class="blink" cx="{n(mast)}" cy="{n(top - 14)}" r="1.6" fill="#ff5d5d"/>'
               f'<g class="sway" style="transform-origin:{n(mast - 44)}px {n(top)}px"><path stroke="{c["label"]}" stroke-width=".8" d="M{n(mast - 44)} {n(top)}v17"/>'
               f'<path fill="{c["lit"][2]}" d="{box(mast - 50, top + 17, 12, 4)}"/></g>')
    return "".join(out)


def square(today, c, night):
    """Площадь Ала-Тоо: флаг круглый год, ёлка с 10 декабря по 14 января."""
    out = [f'<path stroke="{c["edge"]}" stroke-width="1.8" d="M44 {GROUND}V268"/><circle cx="44" cy="267" r="1.8" fill="{c["lit"][2]}"/>'
           f'<g class="wave" style="transform-origin:45px 280px"><path fill="#e8112d" d="M45 270q8-3 15 0t15 0v19q-8 3-15 0t-15 0z"/>'
           f'<circle cx="60" cy="279.5" r="4.6" fill="#ffd34d"/><circle cx="60" cy="279.5" r="2.1" fill="none" stroke="#e8112d" stroke-width=".8"/></g>']
    if (today.month, today.day) >= (12, 10) or (today.month, today.day) <= (1, 14):
        green, light = ("#1f5a4c", "#2f7a64") if night else ("#2f7f68", "#46a083")
        out.append(f'<path fill="#6b4a3a" d="{box(20, GROUND - 6, 4, 6)}"/>'
                   f'<path fill="{green}" d="M22 366l9 19h-5l9 18h-5l10 27H4l10-27H9l9-18h-5z"/>'
                   f'<path fill="{light}" d="M22 366l3 19h-5zM22 385l5 18h-8zM22 403l6 27h-9z" opacity=".7"/>'
                   f'<path fill="#ffe27a" d="M22 356l2.200 5.6 6 .4-4.6 3.8 1.5 5.9-5.1-3.3-5.1 3.3 1.5-5.9-4.6-3.8 6-.4z"/>')
        bulbs = [(18, 382, 0), (26, 386, 1), (15, 397, 2), (23, 396, 0), (30, 401, 1), (12, 411, 1), (20, 411, 2), (28, 413, 0),
                 (34, 420, 2), (9, 424, 0), (17, 425, 1), (25, 424, 2), (32, 427, 1)]
        for wave, color in enumerate(("#ff6b7a", "#ffd34d", "#8fd3ff")):
            dots = "".join(f'<circle cx="{x}" cy="{y}" r="1.7"/>' for x, y, w in bulbs if w == wave)
            out.append(f'<g class="bulb" style="animation-delay:{-wave * 0.4:g}s" fill="{color}">{dots}</g>')
    return "".join(out)


def street(c, season, night, centers):
    out = [f'<rect y="{GROUND}" width="{W}" height="{H - GROUND}" fill="{c["road"]}"/>'
           f'<rect y="{GROUND}" width="{W}" height="1.6" fill="{c["snow"] if season == "winter" else c["curb"]}"/>'
           f'<path stroke="{c["lane"]}" stroke-width="1.4" stroke-dasharray="14 12" d="M0 473H{W}"/>']
    lamp = "#ffdc9a" if night else "#fff"
    for i in range(1, 12, 2):                                # фонари между домами
        x = LEFT + SLOT * i
        out.append((f'<circle cx="{n(x)}" cy="412" r="13" fill="url(#lamp)"/>' if night else "")
                   + f'<path stroke="{c["label"]}" stroke-width="1" d="M{n(x)} {GROUND}v-23"/><circle cx="{n(x)}" cy="412" r="1.9" fill="{lamp}"/>')
    for i in range(2, 12, 2):                                # тополя
        x, leaf = LEFT + SLOT * i, c["leaves"][season]
        if season == "winter":
            out.append(f'<path stroke="{leaf}" stroke-width="1" fill="none" d="M{n(x)} {GROUND}v-27m0 17l-3.5-9m3.500 5l3.500-9m-3.5 3l-2.5-7m2.500 3l2-6"/>')
        else:
            out.append(f'<path stroke="{c["edge"]}" d="M{n(x)} {GROUND}v-7"/><ellipse cx="{n(x)}" cy="{GROUND - 18}" rx="3.6" ry="13.5" fill="{leaf}"/>'
                       f'<ellipse cx="{n(x + 1)}" cy="{GROUND - 20}" rx="1.5" ry="9" fill="#fff" opacity=".22"/>')
    # маршрутка
    body, glass = ("#c9c5ea", "#ffd98a") if night else ("#ffffff", "#8fa3d8")
    beam = '<path fill="url(#beam)" d="M40 9l74-7v18z"/>' if night else ""
    out.append(f'<g class="drive"><g transform="translate(590 459)">{beam}'
               f'<path fill="{body}" d="M2 1h28q4 0 6 4l4 5v6H0V3q0-2 2-2z"/><path fill="{glass}" d="{box(3, 4, 6, 5)}{box(11, 4, 6, 5)}{box(19, 4, 6, 5)}M27 4h3q2 0 3 2l2 3h-8z"/>'
               f'<circle cx="9" cy="16.5" r="3.2" fill="#23234f"/><circle cx="31" cy="16.5" r="3.2" fill="#23234f"/>'
               f'<rect x="-.5" y="10" width="2" height="3" fill="#ff5d5d"/></g></g>')
    return "".join(out)


# ---------------------------------------------------------------- картинка

# Вместо плавности steps(): всё меняется в общем такте, не чаще 15 раз в секунду.
# При 60 кадрах картинка занимала треть ядра процессора.
STYLE = """
.on{animation:on .6s linear backwards}.rise{animation:rise 1.8s cubic-bezier(.16,.84,.3,1) backwards}
.late{animation:late 1.2s ease-out 3.2s backwards}.star{animation:star 6s steps(15) infinite}
.blink{animation:blink 2.4s steps(2,jump-none) infinite}.bulb{animation:bulb 1.6s steps(4) infinite}
.pulse{animation:pulse 2s steps(5) infinite}.sway{animation:sway 5s steps(25) infinite alternate}
.wave{animation:wave 2.6s steps(13) infinite alternate}.drive{animation:drive 22s steps(330) -9s infinite}
.tail{transform-origin:4px -1px;animation:tail 3.2s steps(16) infinite alternate}.drift{animation:drift 40s steps(200) infinite alternate}
.shoot{fill:none;opacity:0;animation:shoot 14s ease-in 5s infinite}.small{display:none}
@keyframes on{0%{opacity:0}30%{opacity:.9}45%{opacity:.2}70%{opacity:1}}
@keyframes rise{from{transform:translateY(90px)}}@keyframes late{from{opacity:0}}
@keyframes star{50%{opacity:.35}}@keyframes blink{to{opacity:.1}}@keyframes bulb{50%{opacity:.25}}
@keyframes pulse{50%{opacity:.15}}@keyframes sway{from{transform:rotate(-7deg)}to{transform:rotate(7deg)}}
@keyframes tail{from{transform:rotate(-14deg)}to{transform:rotate(16deg)}}
@keyframes wave{from{transform:skewY(-4deg)}to{transform:skewY(5deg) scaleX(.94)}}
@keyframes drive{from{transform:translateX(-720px)}to{transform:translateX(360px)}}
@keyframes fall{to{transform:translate(-26px,486px)}}@keyframes drift{to{transform:translateX(46px)}}
@keyframes shoot{0%{opacity:0;transform:translate(-40px,-14px)}2%{opacity:1}5%,100%{opacity:0;transform:translate(70px,24px)}}
@media(max-width:560px){.small{display:inline}.big{display:none}}
@media(prefers-reduced-motion:reduce){*{animation:none!important}}
"""


def snowfall(c):
    rng, out = Random("snow"), []
    for speed, size, count in ((15, 1, 26), (11, 1.5, 18), (8, 2.1, 9)):
        flakes = [(rng.uniform(0, W + 30), rng.uniform(0, H)) for _ in range(count)]
        dots = "".join(f'<circle cx="{n(x)}" cy="{n(y + shift)}" r="{size}"/>' for shift in (-H, 0) for x, y in flakes)
        out.append(f'<g class="fall" style="animation:fall {speed}s steps({speed * 15}) infinite" fill="#fff" opacity=".75">{dots}</g>')
    return "".join(out)


def flag(x, y, words, c):
    """Флажок на вершине с числом вкладов за неделю."""
    side = "end" if x > W - 180 else "start"
    shift = -6 if side == "end" else 13
    return (f'<g class="big"><g class="late"><path stroke="{c["note"]}" stroke-width="1" d="M{n(x)} {n(y + 1)}v-15"/>'
            f'<path fill="#ff5d6c" d="M{n(x + .5)} {n(y - 14)}l9 3-9 3.5z"/>'
            + text(words, x + shift, y - 6, 11.5, c["note"], anchor=side) + "</g></g>")


def picture(days, today, c, night):
    months = last_months(today)
    season = ("winter", "spring", "summer", "autumn")[today.month % 12 // 3]
    this_year, last_year = weekly(days, months), weekly(days, months, back=1)
    top = max([count for _, count, _ in this_year + last_year] + [30])
    snowline = SNOW[today.month - 1]
    far = ridge(last_year, top, 330, "far")
    near = ridge(this_year, top, 356, "near")

    houses, glows, centers = [], [], []
    for index, (year, month) in enumerate(months):
        drawn, glow, center = house(index, year, month, days, today, c, season == "winter", night)
        houses.append(drawn)
        glows += glow
        centers.append(center)

    rng, blocks, x = Random("back row"), [], -6
    while x < W:                                             # дальние дома без окон: в них нет данных
        width = rng.uniform(16, 34)
        blocks.append(box(x, GROUND - rng.uniform(34, 104), width, 110))
        x += width + rng.uniform(-3, 4)

    best = max(this_year, key=lambda week: week[1])
    best_before = max(last_year, key=lambda week: week[1])
    height = lambda count: SUMMIT * (count / top) ** 0.62
    labels = [text(date(y, m, 1).strftime("%b"), x, 452, 11, c["lit"][2] if i == 11 and night else c["label"], anchor="middle", attrs='class="big"')
              + text(date(y, m, 1).strftime("%b")[0], x, 459, 25, c["label"], anchor="middle", attrs='class="small"')
              for i, ((y, m), x) in enumerate(zip(months, centers))]
    stops = lambda colors: [(i / (len(colors) - 1), color, 1) for i, color in enumerate(colors)]
    span = 'gradientUnits="userSpaceOnUse" x1="0" x2="0" y1="0" y2="350"'
    alt = f"{NAME}, {ROLE}. City and mountains drawn from GitHub contributions"
    parts = [
        f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {W} {H}" width="{W}" height="{H}" role="img" aria-label="{alt}">',
        f"<style>{STYLE.strip()}</style><defs>",
        gradient("sky", stops(c["sky"]), units=span),
        gradient("haze", [(0, c["haze"], 0), (1, c["haze"], 0.62)]),
        gradient("beam", [(0, "#ffe6a3", 0.55), (1, "#ffe6a3", 0)], vertical=False),
        gradient("tail", [(0, "#fff", 0), (1, "#fff", 1)], vertical=False),
        '<radialGradient id="halo"><stop stop-color="#fff0cf" stop-opacity=".5"/><stop offset=".35" stop-color="#fff0cf" stop-opacity=".16"/><stop offset="1" stop-color="#fff0cf" stop-opacity="0"/></radialGradient>',
        '<radialGradient id="lamp"><stop stop-color="#ffd58a" stop-opacity=".42"/><stop offset="1" stop-color="#ffd58a" stop-opacity="0"/></radialGradient>',
        '<filter id="soft" x="-5%" y="-20%" width="110%" height="140%"><feGaussianBlur stdDeviation="4"/></filter>',
        f'<clipPath id="card"><rect width="{W}" height="{H}" rx="14"/></clipPath></defs><g clip-path="url(#card)">',
        sky(c, night, today),
        '<g class="rise">', mountains("far", *far, 330, c["far"], c["far_snow"], c["far_shade"], snowline + 10), "</g>",
        f'<rect y="215" width="{W}" height="135" fill="url(#haze)"/>',
        '<g class="rise" style="animation-delay:.15s">', mountains("near", *near, 356, c["near"], c["near_snow"], c["near_shade"], snowline), "</g>",
        f'<path fill="{c["hill"]}" d="M0 {H}V352q120-16 250-4t240-6 210 6 146-8V{H}z"/>',
        f'<rect y="290" width="{W}" height="90" fill="url(#haze)" opacity=".45"/>',
        f'<path fill="{c["back"]}" d="{"".join(blocks)}"/>',
        square(today, c, night),
        f'<path class="late" fill="{c["lit"][2]}" opacity="{c["glow"]}" filter="url(#soft)" d="{"".join(glows)}"/>' if c["glow"] else "",
        "".join(houses), street(c, season, night, centers), "".join(labels),
        flag(best_before[0], 330 - height(best_before[1]), f"{best_before[1]} in a week, {best_before[2].year}", c)
        if best_before[1] > best[1] else "",
        flag(best[0], 356 - height(best[1]), f"{best[1]} in a week", c),
        snowfall(c) if season == "winter" else "",
        '<g class="big">', text(NAME, 34, 80, 52, c["title"], "display", track=-28, space=-230), text(ROLE, 37, 110, 19, c["sub"]), "</g>",
        '<g class="small">', text(NAME, 34, 90, 68, c["title"], "display", track=-28, space=-230), text(ROLE, 38, 136, 33, c["sub"], track=-20), "</g>",
        "</g></svg>",
    ]
    return "".join(parts)


def main():
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("--days", help="взять вклады из файла, а не из GitHub")
    # День меняется в шесть утра: GitHub запускает ночные задания с опозданием на 3-4 часа
    parser.add_argument("--today", type=date.fromisoformat, default=(datetime.now(BISHKEK) - timedelta(hours=6)).date())
    parser.add_argument("--name", default="year", help="имя файлов в assets")
    options = parser.parse_args()
    if options.days:
        days = {date.fromisoformat(k): tuple(v) for k, v in json.loads(Path(options.days).read_text()).items()}
    else:
        year, month = last_months(options.today)[0]
        start = date(year, month, 1)
        days = fetch(start.replace(year=year - 1), start - timedelta(1)) | fetch(start, options.today)
    days = {day: value for day, value in days.items() if day <= options.today}
    save(f"{options.name}-dark.svg", picture(days, options.today, NIGHT, night=True))
    save(f"{options.name}-light.svg", picture(days, options.today, DAY, night=False))


if __name__ == "__main__":
    main()
