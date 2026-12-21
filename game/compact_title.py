"""Touch layouts for the title menu. The desktop title handles the same actions."""
from functools import lru_cache

import pygame as pg
import hd

from chapter_ui import GOLD, INK, LINE, MINT, MUTED, PANEL, PAPER, diamond, plate, veil
from preferences import managed_display
from title_menu import (BACK, BUTTONS, CANCEL, HELP, REPLACE, ROWS, TABS, bell,
                        chevron, icon, menu_rect, row_rect, tab_rect)


def draw(panel, title):
    if title.page == "home":
        _home(panel, title)
        return
    veil(panel.surface)
    if title.page == "confirm":
        _confirm(panel, title)
    elif title.capture:
        _keyboard(panel, title)
    else:
        _options(panel, title)


@lru_cache(maxsize=2)
def _shade(width, height, tall):
    """Keep the lettering legible when the moon moves behind it on narrow screens."""
    stops = (176, 176, 130, 0, 0, 100, 212)
    if tall and height >= 900:
        stops = (165, 165, 125, 10, 0, 0, 0, 0, 0, 100, 212)
    strip = pg.Surface((1, len(stops)), pg.SRCALPHA)
    for y, alpha in enumerate(stops):
        strip.set_at((0, y), (8, 11, 33, alpha))
    if not tall:
        strip = pg.transform.rotate(strip.subsurface((0, 0, 1, 4)), 90)
        width = width * 2 // 3
    return pg.transform.smoothscale(strip, (width, height))


def _home(panel, title):
    s, h = panel.surface, panel.h
    hd.title_shade(s,_shade(panel.w, h, panel.tall))
    if panel.tall:
        cx, width = panel.w // 2, 490
        step = min(110, h // 9 + 12)
        start = h - 4 * step - h // 10
        top = h // 16
    else:
        cx, width = 236, 404
        step = min(92, h // 8 + 6)
        start = (h - 4 * step) // 2 + min(70, h // 10)
        top = max(24, start - 184)

    x = cx - width // 2
    if start - top > 142:
        bell(s, cx, top)
        top += 20
    else:
        top -= 16
    logo = pg.Rect(x, top, width, min(112, start - top - 40))
    subtitle = pg.Rect(x, logo.bottom, width, 32)
    for rect, text, size, style, color in (
        (logo, "Briarbell", 88, "title", PAPER),
        (subtitle, "T H E   E I G H T   R E A L M S", 21, "bold", GOLD),
    ):
        panel.label(rect.move(2, 3), text, size=size, style=style, color=INK)
        panel.label(rect, text, size=size, style=style, color=color)

    for i, name in enumerate(BUTTONS):
        r = pg.Rect(x, start + i * step, width, step - step // 7)
        enabled = i != 1 or title.can_resume
        active = title.selected == i
        color = GOLD if active else PAPER if enabled else "#8790a6"
        plate(s, *r, GOLD if active else LINE, "#2a3049" if active else INK)
        icon(s, i, x + 36, r.centery, color)
        panel.label(r.inflate(-138, 0), name, color=color, style="title",
                    size=min(31, step // 2), align="left")
        if active:
            chevron(s, r.right - 32, r.centery, 1, GOLD)
        if enabled:
            panel.bind(r, menu_rect(i).center)

    y = start + 4 * step
    if title.message:
        panel.label((x, y, width, min(h - y, 64)), title.message, size=20, color=GOLD, lines=2)
        return
    panel.label((x, y, width, 34), title.preview, size=21, color=MUTED)
    if title.can_resume and y + 54 < h:
        for i in range(8):
            color = GOLD if i < title.available else LINE
            diamond(s, cx + 44 * i - 154, y + 46, 8 if i + 1 == title.level else 5, color)


def _confirm(panel, title):
    box = pg.Rect(0, 0, min(700, panel.w - 36), 300)
    box.center = panel.surface.get_rect().center
    plate(panel.surface, *box, GOLD)
    x, y, w = box.x + 22, box.y + 20, box.w - 44
    panel.label((x, y, w, 60), "Start a new adventure?", size=34, style="title")
    panel.label((x, y + 68, w, 40), "Starting over will replace your saved game.", color=MUTED)
    panel.label((x, y + 113, w, 36), title.preview, color=GOLD)
    half = w // 2
    panel.button((x, y + 180, half - 7, 72), "Cancel", CANCEL.center, active=not title.replace)
    panel.button((x + half + 7, y + 180, half - 7, 72), "Start over", REPLACE.center,
                 active=title.replace)


def _keyboard(panel, title):
    """Allow remapping even if the device has no hardware keyboard."""
    box = pg.Rect(0, 0, min(690, panel.w - 36), min(680, panel.h - 36))
    box.center = panel.surface.get_rect().center
    plate(panel.surface, *box, GOLD)
    x, y, w = box.x + 16, box.y + 14, box.w - 32
    step = (box.h - 22) // 6
    panel.label((x, y, w - 150, step - 8), ROWS[3][title.row][1], size=30, style="title")
    panel.button((x + w - 140, y, 140, step - 8), "Cancel", pg.K_ESCAPE)
    for i, letter in enumerate("abcdefghijklmnopqstuvwxyz"):
        rect = (x + i % 5 * (w + 8) // 5, y + (i // 5 + 1) * step, (w + 8) // 5 - 8, step - 8)
        panel.button(rect, letter.upper(), ord(letter), size=26)


def _options(panel, title):
    s = panel.surface
    box = pg.Rect(12, 0, panel.w - 24, min(820, panel.h - 24))
    box.centery = panel.h // 2
    plate(s, *box, LINE)
    head = min(80, box.h // 8)
    x, y, w = box.x + 16, box.y + 10, box.w - 32
    panel.label((x, y, w - 172, head - 4), "Options", size=35, style="title", align="left")
    panel.button((x + w - 160, y, 160, head - 4), "Done", BACK.center, accent=GOLD)
    for i, name in enumerate(TABS):
        rect = (x + i * (w + 8) // 4, y + head + 4, (w + 8) // 4 - 8, head - 4)
        panel.button(rect, name, tab_rect(i).center, active=i == title.tab,
                     accent=GOLD if i == title.tab else PAPER)

    y += head * 2 + 10
    bottom = box.bottom - min(64, box.h // 9)
    step = (bottom - y) // (4, 4, 3, 5)[title.tab]
    for i, (name, label) in enumerate(ROWS[title.tab]):
        r = pg.Rect(x, y + (i % 5) * step, w, step - 7)
        if title.tab == 3:
            r.width = w // 2 - 4
            r.x += (i // 5) * (w // 2 + 4)
        _row(panel, title, r, i, name, label)

    if title.tab == 1:
        # Preview the current filter on a crop with the same aspect as the free space.
        preview = pg.Rect(x, y + 2 * step, w, 2 * step - 7)
        sample = pg.Rect(0, 0, 240, round(240 * preview.h / w))
        sample.center = (329, 122)
        hd.backdrop(s.subsurface(preview),title.art.frame.subsurface(sample),title.prefs.scale)
        pg.draw.rect(s, LINE, preview, 1)
    current = ROWS[title.tab][title.row][0]
    tip = HELP.get(current, "Choose an action to change its key. Shared keys swap places.")
    if current in ("fullscreen", "width") and managed_display():
        tip = "Your device controls the screen size and orientation."
    panel.label((x, bottom, w, box.bottom - bottom - 6), title.message or tip,
                size=19, color=MINT, lines=2)


def _row(panel, title, r, index, name, label):
    target = row_rect(title.tab, index)
    values = title.prefs.values
    native = name in ("fullscreen", "width") and managed_display()
    disabled = native or (name == "width" and values["fullscreen"])
    active = title.row == index and not disabled
    s = panel.surface
    plate(s, *r, GOLD if active else LINE, "#303651" if active else PANEL)
    if title.tab == 3:
        key = title.prefs.keys.get(name, "")
        panel.label((r.x + 14, r.y, r.w - 72, r.h), label, align="left")
        panel.label((r.right - 56, r.y, 52, r.h), key, color=MINT)
        panel.bind(r, target.center)
        return

    value = values[name]
    start = r.x + 2 * r.w // 5
    panel.label((r.x + 16, r.y, start - r.x - 26, r.h), label,
                align="left", color=MUTED if disabled else PAPER)
    if name in ("master", "music", "effects"):
        track = pg.Rect(start + 18, r.centery - 4, r.right - start - 112, 8)
        pg.draw.rect(s, LINE, track, border_radius=4)
        filled = track.copy()
        filled.w = round(value * track.w / 100)
        pg.draw.rect(s, MINT, filled, border_radius=4)
        pg.draw.circle(s, GOLD if active else PAPER, (filled.right, r.centery), 12)
        panel.label((r.right - 80, r.y, 72, r.h), f"{value}%")

        def slider(pos):
            # Title.change maps the original slider's 557..887 range to 0..100%.
            fraction = max(0, min(1, (pos[0] - track.left) / track.w))
            return 557 + round(fraction * 330), target.centery

        panel.bind((start, r.y, r.right - start - 74, r.h), slider)
        return

    if name == "chimes":
        value = "On" if value else "Off"
    elif name == "fullscreen":
        value = "Automatic" if native else "Fullscreen" if value else "Windowed"
    elif name == "width":
        value = "Automatic" if disabled else f"{value} × {value * 9 // 16}"
    elif name == "fps":
        value = f"{value} FPS"
    panel.label((start + 48, r.y, r.right - start - 96, r.h), value,
                color=MUTED if disabled else MINT)
    if not disabled:
        chevron(s, start + 22, r.centery, -1, PAPER)
        chevron(s, r.right - 22, r.centery, 1, PAPER)
        mid = (start + r.right) // 2
        panel.bind((r.x, r.y, mid - r.x, r.h), (558, target.centery))
        panel.bind((mid, r.y, r.right - mid, r.h), (1010, target.centery))
