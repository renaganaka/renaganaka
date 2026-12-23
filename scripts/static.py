#!/usr/bin/env python3
"""Картинки, которые не меняются каждый день: дом со стеком, карточки, адресные таблички.

    python3 scripts/static.py
"""
from random import Random

from kit import cat, gradient, n, save, text

MOTION = "@media(prefers-reduced-motion:reduce){*{animation:none!important}}"
NARROW = ".small{display:none}@media(max-width:560px){.small{display:inline}.big{display:none}}"

NIGHT = dict(
    ink="#e9e6ff", soft="#a9a5d2", line="#3d3f78", outer="#33356c", slab="#474a8c", shaft="#15173a",
    roof="#1a1c44", web="#43325f", api="#2b3269", data="#20234f", soil="#171a35", stone="#262a54", snow="#eeecff",
    desk="#8a5b45", dark="#1b1c42", metal="#8f93c9", paper="#f3efff", warm="#f5ba57", hot="#ffe7a6",
    rose="#ee8f92", mint="#7fe0c6", blue="#7f9cf5", case="#0b0c26", rim="#5b60ad", ground="#eeecff", lampglow=0.5, wood="#6b4a3a",
    chip="#ffffff1f", teal=["#17404d", "#1c5a5b"], plum=["#2d2b68", "#4d3c7e"],
)
DAY = dict(
    ink="#1f2047", soft="#5f5b8f", line="#b9b4dc", outer="#a9a3d6", slab="#8f89c6", shaft="#d6d2ee",
    roof="#eceafa", web="#fff0e2", api="#e6ebff", data="#d9dcf3", soil="#e9e5f5", stone="#d2cdea", snow="#ffffff",
    desk="#c98d68", dark="#3a3768", metal="#8a8cc0", paper="#ffffff", warm="#f0a030", hot="#ffd98a",
    rose="#ec7f86", mint="#1fa588", blue="#5b7bea", case="#2a2755", rim="#2a2755", ground="#c3cdf0", lampglow=0.35, wood="#8a6650",
    chip="#ffffffb0", teal=["#d3f1ea", "#bfe6e2"], plum=["#e9e4fb", "#dcd2f5"],
)


def r(x, y, w, h, fill, rx=0, extra=""):
    return f'<rect x="{n(x)}" y="{n(y)}" width="{n(w)}" height="{n(h)}" fill="{fill}"' + (f' rx="{n(rx)}"' if rx else "") + f" {extra}/>"


def o(x, y, radius, fill, extra=""):
    return f'<circle cx="{n(x)}" cy="{n(y)}" r="{n(radius)}" fill="{fill}" {extra}/>'


def d(path, fill="none", stroke="", width=1.0, extra=""):
    pen = f' stroke="{stroke}" stroke-width="{n(width)}" stroke-linecap="round" stroke-linejoin="round"' if stroke else ""
    return f'<path fill="{fill}"{pen} {extra} d="{path}"/>'


def svg(width, height, label, style, defs, *parts):
    return (f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {width} {height}" width="{width}" height="{height}" '
            f'role="img" aria-label="{label}"><style>{style}{MOTION}</style><defs>{defs}</defs>{"".join(parts)}</svg>')


# ---------------------------------------------------------------- дом в разрезе

FLOORS = [                      # что, чем, середина этажа
    ("Phone", "Ionic, Capacitor", 74),
    ("Web", "Angular, React, TypeScript", 172),
    ("API", "Python, Django, DRF", 266),
    ("Data", "PostgreSQL, Redis, Docker", 360),
]
TRIP = [(0, 0), (4, 0), (13, 2), (17, 2), (23, 3), (30, 3), (36, 2), (39, 2), (48, 0), (53, 0),     # с телефона
        (58, 1), (62, 1), (67, 2), (71, 2), (77, 3), (84, 3), (89, 2), (92, 2), (96, 1), (98, 1), (100, 0)]   # с сайта


def lift_style():
    """Лифт и подсветка этажей едут по одному расписанию TRIP."""
    stops = "".join(f"{at}%{{transform:translateY({floor * 94}px);animation-timing-function:steps({max(1, round((then - at) * 0.24 * 15))})}}"
                    for (at, floor), (then, _) in zip(TRIP, TRIP[1:] + [(101, 0)]))
    css = [f"@keyframes ride{{{stops}}}.ride{{animation:ride 24s infinite}}"]
    for floor in range(4):
        marks = []
        for (a, here), (b, there) in zip(TRIP, TRIP[1:]):
            if here == there == floor:
                marks += [f"{max(a - 1, 0)}%{{opacity:.25}}", f"{a}%,{b}%{{opacity:1}}", f"{min(b + 1, 100)}%{{opacity:.25}}"]
        css.append(f"@keyframes f{floor}{{0%,100%{{opacity:.25}}{''.join(marks)}}}.f{floor}{{animation:f{floor} 24s linear infinite}}")
    down = "0%,29%{opacity:1}30%,52%{opacity:0}53%,83%{opacity:1}84%,99%{opacity:0}100%{opacity:1}"
    up = "0%,29%{opacity:0}30%,52%{opacity:1}53%,83%{opacity:0}84%,99%{opacity:1}100%{opacity:0}"
    css.append(f"@keyframes ask{{{down}}}@keyframes answer{{{up}}}.ask{{animation:ask 24s linear infinite}}.answer{{opacity:0;animation:answer 24s linear infinite}}")
    return "".join(css)


def roof_floor(c):
    """Крыша: телефон размером с рекламный щит, гирлянда, кот и антенна."""
    bulbs = "".join(o(x, y, 2.3, color, f'class="bulb" style="animation-delay:{-i * 0.4:g}s"')
                    for i, (x, y, color) in enumerate([(166, 41, c["warm"]), (188, 53, c["rose"]), (211, 61, c["warm"]), (235, 65, c["mint"]),
                                                       (259, 65, c["warm"]), (283, 61, c["rose"]), (306, 54, c["warm"]), (328, 45, c["mint"])]))
    screen = (r(93, 24, 52, 92, c["roof"], 7) + r(110, 27, 18, 3.4, c["case"], 1.7) + r(98, 36, 26, 4, c["soft"], 2)
              + r(98, 44, 42, 22, "url(#sun)", 4) + r(102, 49, 16, 3, "#fff", 1.5) + r(102, 55, 24, 5, "#fff", 2)
              + "".join(o(102, y, 3.6, color) + r(109, y - 3, 20, 2.6, c["ink"], 1.3) + r(109, y + 1.4, 13, 2, c["soft"], 1)
                        for y, color in ((74, c["blue"]), (85, c["mint"]), (96, c["rose"]))) + r(98, 104, 42, 8, c["blue"], 4))
    return "".join([
        d("M100 122l-12-30M138 122l12-30", stroke=c["line"], width=2.4),
        r(88, 18, 62, 104, c["case"], 11, f'stroke="{c["rim"]}" stroke-width="1.6"'), screen,
        d("M150 32C200 70 290 76 350 34", stroke=c["line"], width=1.3), bulbs,
        # антенна
        d("M306 122V84M298 122l8-14 8 14", stroke=c["metal"], width=2), d("M294 72a16 16 0 0 0 24 20z", c["metal"]), d("M306 82l8-9", stroke=c["metal"], width=1.6), o(315, 72, 2.2, c["rose"]),
        "".join(d(f"M{320 + k * 6} {61 - k * 4}q{7 + k * 2} {5 + k * 2} {4 + k} {15 + k * 4}", stroke=c["rose"], width=1.8, extra=f'class="wave" style="animation-delay:{k * 0.4:g}s"') for k in range(3)),
        # кадка с деревцем
        r(182, 108, 18, 14, c["wood"], 2), o(191, 98, 10, c["mint"], 'opacity=".75"'), o(185, 103, 7, c["mint"], 'opacity=".6"'),
        # кот
        cat(246, 121, 1.5, c["line"]),
        d("M0 0l15-6-6 14-3-5.5z", c["ink"], extra='class="plane"'),
    ])


def web_floor(c):
    """Второй этаж: стол, два монитора, код печатается сам."""
    code = "".join(r(x, 153 + i * 6, w, 2.6, color, 1.3, f'class="type" style="animation-delay:{i * 0.4:g}s"')
                   for i, (x, w, color) in enumerate([(232, 22, c["rose"]), (237, 27, c["blue"]), (237, 18, c["mint"]), (242, 24, c["paper"]), (237, 12, c["warm"]), (232, 8, c["rose"])]))
    return "".join([
        # окно с горами
        r(64, 142, 52, 44, c["shaft"], 3), d("M64 186v-14l12-14 9 11 11-17 20 24v10z", c["blue"], extra='opacity=".55"'), d("M96 152l-5 8 5-2 5 3z", c["snow"]), o(105, 150, 3.4, c["hot"]),
        d("M90 142v44M64 164h52", stroke=c["outer"], width=2), r(62, 140, 56, 48, "none", 3, f'stroke="{c["outer"]}" stroke-width="3"'),
        # мониторы
        r(142, 146, 76, 48, c["dark"], 4), r(146, 150, 68, 40, c["paper"], 2), r(146, 150, 15, 40, c["blue"], 2, 'opacity=".85"'),
        r(165, 154, 22, 14, c["warm"], 2), r(190, 154, 20, 14, c["rose"], 2, 'opacity=".8"'),
        d("M166 186l9-8 8 4 10-9 8 5 9-9", stroke=c["mint"], width=2.2),
        r(226, 146, 56, 48, c["dark"], 4), code,
        d("M180 194v10m-10 0h20M254 194v10m-10 0h20", stroke=c["metal"], width=3),
        # стол
        r(130, 204, 168, 5, c["desk"], 2), d("M140 209v7M288 209v7", stroke=c["desk"], width=4),
        r(196, 200, 28, 4, c["metal"], 1.5), r(288, 196, 7, 8, c["rose"], 1.5), d("M295 198q4 0 4 2.5t-4 2.5", stroke=c["rose"], width=1.5),
        d("M290 192q-2-3 0-5.5t0-5M294 192q-2-3 0-5.5", stroke=c["soft"], width=1.1, extra='class="steam"'),
        # торшер
        r(276, 130, 84, 86, "url(#lamp)"), d("M326 216v-44", stroke=c["metal"], width=2), r(317, 214, 18, 2.6, c["metal"], 1.3), d("M317 172l4-15h10l4 15z", c["hot"]),
    ])


def api_floor(c):
    """Первый этаж: почтовое отделение. Запросы раскладывают по ячейкам и отправляют к лифту."""
    rng, cells = Random("post"), []
    names = ("GET", "POST", "PATCH", "DELETE")
    for col in range(4):
        x = 64 + col * 35
        cells.append(text(names[col], x + 16, 238.5, 8, c["soft"], anchor="middle"))
        for row in range(4):
            y = 243 + row * 16
            cells.append(r(x, y, 32, 13, c["dark"], 1.5))
            if rng.random() < 0.62:
                w = rng.choice([14, 18, 22])
                cells.append(r(x + rng.uniform(3, 7), y + 3, w, 10, rng.choice([c["paper"], c["paper"], c["hot"], c["rose"]]), 1))
    letters = "".join(f'<g transform="translate({x} 277)">{r(0, 0, 21, 14, fill, 1.5)}{d("M0 1l10.500 7.5L21 1", stroke=c["soft"], width=1.2)}</g>'
                      for x, fill in ((160, c["paper"]), (214, c["hot"]), (268, c["paper"]), (322, c["rose"])))
    return "".join([
        *cells, r(60, 306, 148, 4, c["desk"], 1),
        # вывеска
        r(244, 234, 84, 24, c["dark"], 5, f'stroke="#7fe0c6" stroke-width="1.6" class="neon"'),
        text("200 OK", 286, 251, 14, "#7fe0c6", "display", "middle", attrs='class="neon"'),
        d("M262 234v-10M310 234v-10", stroke=c["line"], width=1.4),
        # лента к лифту
        '<g clip-path="url(#belt)"><g class="belt">', letters, "</g></g>",
        r(214, 291, 144, 7, c["dark"], 3.5), "".join(o(x, 294.5, 2.2, c["metal"]) for x in range(222, 356, 16)),
        d("M226 298v12M344 298v12", stroke=c["metal"], width=3),
    ])


def data_floor(c):
    """Подвал: базы-бочки, стойка с серверами и контейнеры."""
    def drum(x, tone, delay):
        side = "".join(d(f"M{x} {y}a24 7 0 0 0 48 0", stroke=c["data"], width=1.8, extra='opacity=".75"') for y in (356, 374))
        lamps = "".join(o(x + 38, y, 1.9, c["hot"], f'class="led" style="animation-delay:{delay + k * 0.4:g}s"') for k, y in enumerate((350, 368, 386)))
        return (d(f"M{x} 338v54a24 7 0 0 0 48 0v-54z", tone) + side
                + f'<ellipse cx="{x + 24}" cy="338" rx="24" ry="7" fill="{tone}"/>'
                + f'<ellipse cx="{x + 24}" cy="338" rx="24" ry="7" fill="#fff" opacity=".45"/>' + lamps)
    rack = r(230, 334, 44, 68, c["dark"], 3) + "".join(
        r(234, 338 + i * 10.4, 36, 7.6, c["slab"], 1.5) + "".join(o(239 + k * 5, 341.8 + i * 10.4, 1.4, color, f'class="led" style="animation-delay:{-(i * 3 + k * 2) % 8 * 0.2:g}s"')
                                                             for k, color in enumerate((c["mint"], c["mint"], c["warm"]))) + r(258, 341 + i * 10.4, 9, 1.8, c["metal"], .9) for i in range(6))
    crates = "".join(r(x, y, 32, 19, tone, 1.5) + d("".join(f"M{x + 5 + k * 5.5:g} {y + 4}v11" for k in range(5)), stroke=c["data"], width=1.4, extra='opacity=".6"')
                     for x, y, tone in ((286, 383, c["blue"]), (321, 383, c["rose"]), (303, 362, c["warm"])))
    return "".join([
        d("M48 326h308M64 326v8M140 326v6M300 326v14", stroke=c["line"], width=3),
        drum(62, c["blue"], 0), drum(116, c["mint"], 0.2), drum(170, c["rose"], 0.6), rack, crates,
    ])


def house(c):
    rng = Random("soil")
    stones = "".join(f'<ellipse cx="{n(x)}" cy="{n(y)}" rx="{n(a)}" ry="{n(a * .62)}" fill="{c["stone"]}"/>' for x, y, a in
                     [(rng.choice([rng.uniform(10, 32), rng.uniform(428, 456)]), rng.uniform(332, 418), rng.uniform(3, 8)) for _ in range(16)])
    cabin = (r(368, 62, 38, 58, c["warm"], 4) + r(371, 65, 32, 52, c["hot"], 2.5) + d("M387 65v52", stroke=c["warm"], width=1.2)
             + f'<g class="ask" transform="translate(376 86)">{r(0, 0, 22, 15, "#fff", 2)}{d("M0 1l11 8 11-8", stroke="#c98a3a", width=1.6)}</g>'
             + f'<g class="answer" transform="translate(377 83)">{r(0, 0, 20, 19, "#c98a4b", 2)}{r(8, 0, 4, 19, "#fff1c9")}{d("M4 10l4.500 4.5L16 6", stroke="#1fa588", width=3)}</g>')
    labels = []
    for i, (what, tools, y) in enumerate(FLOORS):
        labels += [d(f"M{420 if i else 414} {y}h{54 if i else 60}", stroke=c["line"], width=1.4, extra='stroke-dasharray="1 5"'),
                   o(484, y, 5.5, c["warm"], f'class="f{i}"'),
                   '<g class="big">', text(what, 504, y - 3, 23, c["ink"], "display"), text(tools, 505, y + 20, 16.5, c["soft"], "sans"), "</g>",
                   '<g class="small">', text(what, 500, y - 6, 34, c["ink"], "display"), text(tools, 501, y + 26, 25.5, c["soft"], "sans", track=-8), "</g>"]
    style = lift_style() + NARROW + (
        ".bulb{animation:dim 2.4s steps(6) infinite}.led{animation:dim 1.6s steps(1) infinite}"
        ".wave{animation:dim 2.4s steps(6) infinite}.neon{animation:neon 7s linear infinite}"
        ".steam{animation:steam 2.4s steps(6) infinite}.belt{animation:belt 3.6s steps(54) infinite}"
        ".type{animation:type 6.4s steps(8) infinite;transform-box:fill-box;transform-origin:0 0}"
        ".plane{opacity:0;animation:plane 9s steps(24) 2s infinite}"
        ".tail{transform-origin:4px -1px;animation:tail 3s steps(15) infinite alternate}"
        "@keyframes plane{0%{opacity:0;transform:translate(322px,62px)}6%{opacity:1}30%{opacity:1}42%,100%{opacity:0;transform:translate(560px,-14px)}}"
        "@keyframes dim{50%{opacity:.25}}@keyframes neon{0%,91%,94%,97%,100%{opacity:1}92%,95%{opacity:.35}}"
        "@keyframes steam{50%{transform:translateY(-2px);opacity:.4}}@keyframes belt{to{transform:translateX(54px)}}"
        "@keyframes type{0%{transform:scaleX(0)}25%,100%{transform:scaleX(1)}}"
        "@keyframes tail{from{transform:rotate(-14deg)}to{transform:rotate(16deg)}}")
    defs = (gradient("sun", [(0, c["rose"], 1), (1, c["warm"], 1)], vertical=False)
            + f'<radialGradient id="lamp"><stop stop-color="{c["hot"]}" stop-opacity="{c["lampglow"]}"/><stop offset="1" stop-color="{c["hot"]}" stop-opacity="0"/></radialGradient>'
            + '<clipPath id="belt"><rect x="214" y="262" width="144" height="30"/></clipPath>')
    return svg(846, 430, "A house in section: phone on the roof, web and API floors, data in the basement, an elevator between them", style, defs,
               d("M0 314h466v98a16 16 0 0 1-16 16H16a16 16 0 0 1-16-16z", c["soil"]), stones,
               r(0, 311, 466, 5, c["ground"], 2.5),
               # коробка дома
               r(40, 122, 380, 292, c["outer"], 6), r(34, 120, 392, 9, c["slab"], 2),
               r(48, 130, 312, 86, c["web"]), r(48, 224, 312, 86, c["api"]), r(48, 318, 312, 86, c["data"]),
               r(362, 54, 50, 74, c["outer"], 4), r(366, 58, 42, 346, c["shaft"]),
               d("M387 58v346", stroke=c["line"], width=1.4),
               roof_floor(c), web_floor(c), api_floor(c), data_floor(c),
               '<g class="ride">', cabin, "</g>",
               r(48, 216, 312, 8, c["slab"]), r(48, 310, 312, 8, c["slab"]),
               *labels)


# ---------------------------------------------------------------- карточки проектов

def card(c, label, tone, title, lines, tags, art, defs=""):
    """Карточка 415 на 226: слева текст, справа картинка."""
    y, words = 78, []
    for group, ink in zip(lines, (c["ink"], c["soft"])):
        for row in group:
            words.append(text(row, 25, y, 15, ink, "sans"))
            y += 20
        y += 8
    x, chips = 24, []
    for tag in tags:
        width = len(tag) * 6.9 + 17
        chips += [r(x, 184, width, 22, c["chip"], 11), text(tag, x + width / 2, 199, 11.5, c["ink"], anchor="middle")]
        x += width + 6
    return svg(415, 226, label, "", gradient("bg", [(0, tone[0], 1), (1, tone[1], 1)]) + '<clipPath id="card"><rect width="415" height="226" rx="14"/></clipPath>' + defs,
               '<g clip-path="url(#card)">', r(0, 0, 415, 226, "url(#bg)"), art, text(title, 24, 48, 24, c["ink"], "display", track=-20, space=-180), *words, *chips, "</g>")


def insaf(c):
    screen = c["roof"]
    rows = "".join(o(310, y, 7, tone, 'opacity=".9"') + r(322, y - 5, 34, 3.6, c["ink"], 1.8) + r(322, y + 2, 22, 3, c["soft"], 1.5) + r(366, y - 2, 14, 3.6, ink, 1.8)
                   for y, tone, ink in ((158, c["blue"], c["mint"]), (180, c["rose"], c["soft"]), (202, c["mint"], c["mint"])))
    bars = "".join(r(302 + i * 11, 142 - h, 7, h, c["warm"] if i == 5 else c["blue"], 2, "" if i == 5 else 'opacity=".55"') for i, h in enumerate((10, 17, 13, 22, 18, 29, 24)))
    art = "".join([
        o(350, 120, 150, c["mint"], 'opacity=".08"'), o(350, 120, 104, c["mint"], 'opacity=".08"'),
        r(286, 24, 108, 230, c["case"], 17, f'stroke="{c["rim"]}" stroke-width="1.6"'), r(292, 30, 96, 220, screen, 12), r(326, 35, 28, 5, c["case"], 2.5),
        r(300, 48, 38, 4.4, c["ink"], 2.2), o(376, 50, 5, c["rose"]),
        r(299, 60, 82, 46, "url(#sun)", 7), r(306, 68, 26, 3.6, "#fff", 1.8, 'opacity=".8"'), r(306, 76, 46, 7, "#fff", 3), r(306, 94, 18, 4, "#fff", 2, 'opacity=".8"'), o(367, 96, 4.6, "#fff", 'opacity=".55"'), o(373, 96, 4.6, "#fff", 'opacity=".75"'),
        bars, rows])
    return card(c, "Insaf Finance: finance app for iPhone and Android. Screens, API and store releases. Angular, Ionic, Django", c["teal"], "Insaf Finance",
                [["Finance app, live in the", "App Store and Google Play."], ["I work on the screens,", "API and store releases."]], ["Angular", "Ionic", "Django"],
                art, gradient("sun", [(0, c["rose"], 1), (1, c["warm"], 1)], vertical=False))


def kai(c):
    jobs = "".join(r(252, y, 176, 36, c["roof"] if dim else c["paper"], 6, f'stroke="{c["line"]}" stroke-width="1"') + r(259, y + 8, 20, 20, tone, 5)
                   + r(286, y + 10, 58, 4.4, c["soft"] if dim else "#2a2755", 2.2) + r(286, y + 20, 38, 3.6, c["soft"], 1.8, 'opacity=".7"')
                   + r(360, y + 11, 36, 14, c["warm"] if not dim else c["blue"], 7, 'opacity=".9"')
                   for y, tone, dim in ((92, c["rose"], True), (134, c["blue"], False), (176, c["mint"], True)))
    art = "".join([
        o(340, 130, 150, c["rose"], 'opacity=".07"'), o(340, 130, 104, c["rose"], 'opacity=".07"'),
        r(240, 34, 200, 40, c["case"], 10), r(240, 54, 200, 200, c["shaft"]), d("M240 240V44a10 10 0 0 1 10-10h190", stroke=c["rim"], width=1.6),
        *[o(252 + i * 10, 44.5, 3, tone) for i, tone in enumerate((c["rose"], c["warm"], c["mint"]))], r(290, 40, 90, 9, c["dark"], 4.5),
        r(252, 64, 104, 18, c["paper"], 9), o(264, 73, 3.4, "none", 'stroke="#6d68a0" stroke-width="1.6"'), d("M266.600 75.6l3 3", stroke="#6d68a0", width=1.6), r(276, 71, 44, 4, "#b9b4dc", 2), r(362, 64, 44, 18, c["blue"], 9),
        jobs])
    return card(c, "KAI Career: job portal for students and companies. Most of the front end. React, TypeScript, Django", c["plum"], "KAI Career",
                [["Job portal for students", "and companies."], ["I wrote most", "of the front end."]], ["React", "TypeScript", "Django"], art)


# ---------------------------------------------------------------- адресные таблички

ICONS = {
    "telegram": '<path fill="#1f4ea8" d="M7 17.5L29 8.5q2-.6 1.5 1.5L27 26.5q-.5 1.8-2.2.8L19 23l-3 3q-.8.7-1-.5l-.6-5.2L25 11.5 12 19.6l-4.8-1.2q-1-.4-.2-.9z"/>',
    "email": '<g fill="none" stroke="#1f4ea8" stroke-width="2.6" stroke-linejoin="round"><rect x="7" y="10" width="23" height="16.5" rx="2.5"/><path d="M8 12l10.500 8L29 12"/></g>',
    "site": '<g fill="none" stroke="#1f4ea8" stroke-width="2.6" stroke-linejoin="round" stroke-linecap="round"><path d="M6.500 18.500L18.500 8l12 10.500M10 16.500V29h17V16.500"/><path d="M16 29v-7h5v7"/></g>',
}


def plate(kind, street, address):
    """Синяя эмалевая табличка, как на домах в Бишкеке. Одна на обе темы."""
    return svg(274, 66, f"{street}: {address}", "", gradient("enamel", [(0, "#2f66cf", 1), (0.5, "#2556b5", 1), (1, "#1f479a", 1)]),
               r(0, 0, 274, 66, "url(#enamel)", 9), r(4.5, 4.5, 265, 57, "none", 6, 'stroke="#fff" stroke-width="1.8"'),
               text(street, 20, 26, 12, "#cfe0ff"), text(address, 19.5, 47.5, 15.8, "#ffffff", "bold"),
               r(222, 14, 38, 38, "#ffffff", 5), f'<g transform="translate(222.5 14.5)">{ICONS[kind]}</g>')


if __name__ == "__main__":
    for theme, colors in (("dark", NIGHT), ("light", DAY)):
        save(f"house-{theme}.svg", house(colors))
        save(f"insaf-{theme}.svg", insaf(colors))
        save(f"kai-{theme}.svg", kai(colors))
    save("telegram.svg", plate("telegram", "Telegram", "@renaganaka"))
    save("email.svg", plate("email", "Email", "renaganaka@gmail.com"))
    save("site.svg", plate("site", "Website", "renaganaka.github.io"))
