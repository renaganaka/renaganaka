"""Общие детали картинок профиля: буквы и мелкие помощники для SVG.

GitHub не даёт картинкам подгружать шрифты, поэтому текст рисуется контурами
из letters.json (JetBrains Mono и Inter, обе гарнитуры под лицензией OFL).
"""
import json
import re
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
FONTS = json.loads((ROOT / "scripts" / "letters.json").read_text())
PAIR = re.compile(r"(-?\d+) (-?\d+)")


def n(value):
    """Число без лишних нулей: 12.0 -> 12, 3.14159 -> 3.1."""
    return f"{value:.1f}".rstrip("0").rstrip(".") if value % 1 else str(int(value))


def text_width(string, size, font="mono", track=0, space=0):
    face, pen, prev = FONTS[font], space * string.count(" "), ""
    for char in string:
        pen += face["kern"].get(prev + char, 0) + face["glyphs"][char][0] + track
        prev = char
    return (pen - track) * size / face["em"]


def text(string, x, y, size, fill, font="mono", anchor="start", track=0, space=0, attrs=""):
    """Строка текста одним контуром. track и space: добавка к буквам и пробелам, в тысячных кегля."""
    face, pen, prev, outline = FONTS[font], 0, "", []
    for char in string:
        pen += face["kern"].get(prev + char, 0)
        advance, glyph = face["glyphs"][char]
        shift = round(pen)
        outline.append(PAIR.sub(lambda m: f"{int(m[1]) + shift} {m[2]}", glyph))
        pen += advance + track + (space if char == " " else 0)
        prev = char
    x -= {"start": 0, "middle": 0.5, "end": 1}[anchor] * text_width(string, size, font, track, space)
    return (f'<path transform="translate({n(x)} {n(y)}) scale({size / face["em"]:.4g})" '
            f'fill="{fill}" {attrs} d="{"".join(outline)}"/>')


def line(points, close=False):
    """Ломаная через точки."""
    return "M" + "L".join(f"{n(x)} {n(y)}" for x, y in points) + ("Z" if close else "")


def box(x, y, w, h):
    """Прямоугольник как кусок контура: сотни окон складываются в один path."""
    return f"M{n(x)} {n(y)}h{n(w)}v{n(h)}h{n(-w)}z"


def gradient(name, stops, vertical=True, units=""):
    """Линейный градиент. stops: [(доля, цвет, прозрачность)]."""
    direction = 'x2="0" y2="1"' if vertical else 'x2="1" y2="0"'
    body = "".join(f'<stop offset="{at:g}" stop-color="{color}"'
                   + (f' stop-opacity="{alpha:g}"' if alpha < 1 else "") + "/>"
                   for at, color, alpha in stops)
    return f'<linearGradient id="{name}" {units or direction}>{body}</linearGradient>'


def cat(x, y, size, outline="none"):
    """Кот с аватарки: светлый, румяный и довольный. Хвост качает класс tail."""
    fur, shade, face = "#e4def7", "#b9b0dc", "#4a4270"
    return (f'<g transform="translate({n(x)} {n(y)}) scale({size})" stroke-linecap="round">'
            f'<path class="tail" fill="none" stroke="{shade}" stroke-width="2.2" d="M4-1.5q5.500 0 5.5-5t3-4.5"/>'
            f'<path fill="{fur}" stroke="{outline}" stroke-width=".6" d="M-5.5 0c-.8-6 1.5-9.5 5-9.5s6 4 5.8 9.5z"/><path fill="{shade}" d="M2 0q.5-3.5 3.3-3.5V0z"/>'
            f'<path fill="{fur}" d="M-5.6-14.2l.1-4.7 3.4 2.2h1.800l3.400-2.2.1 4.7z"/><path fill="#f3a5b4" d="M-4.9-15.8l.1-1.9 1.4.9zM2.500-15.8l-.1-1.9-1.4.9z"/>'
            f'<ellipse cx="-1.2" cy="-12.8" rx="4.9" ry="4.2" fill="{fur}"/>'
            f'<path fill="none" stroke="{face}" stroke-width=".75" d="M-4.2-13q.9-1.2 1.8 0M0-13q.9-1.2 1.8 0M-1.9-11q.35.5.7 0 .35.5.7 0"/>'
            f'<circle cx="-4.3" cy="-11.6" r=".85" fill="#f3a5b4"/><circle cx="1.9" cy="-11.6" r=".85" fill="#f3a5b4"/></g>')


def save(name, svg):
    path = ROOT / "assets" / name
    path.parent.mkdir(exist_ok=True)
    path.write_text(svg + "\n")
    print(f"{path.relative_to(ROOT)}: {len(svg) / 1024:.0f} КБ")
