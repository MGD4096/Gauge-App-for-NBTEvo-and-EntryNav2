# SPDX-License-Identifier: PolyForm-Noncommercial-1.0.0
"""The engine screen (screen 0): its slots and every frame it shows."""

import math
from .base import ACCENT, ACCENT_LIGHT, AMBER, CARD, FAINT, MUTED, PILL, RED, SS, TEXT, TEXT2, TRACK, UNITS
from . import layout
from .layout import ARC_STEPS, G_STEPS, WARM_COOLANT, WARM_OIL
from .ids import (FUELNUM_MAX, GLYPHS, GNUM_MAX, IMG_ARC, IMG_BIG, IMG_BLANK, IMG_DOT, IMG_FUELNUM,
    IMG_FUELNUM_NONE, IMG_FUEL_UNIT, IMG_GEAR, IMG_GNUM, IMG_GNUM_NONE, IMG_LATNUM, IMG_MARK, IMG_MAXNUM,
    IMG_SCALENUM, IMG_UNIT, MAXNUM_MAX, SCALENUM_MAX, SEP_STRIDE, engine_background)
from .texts import TEXTS, UI_LANGS
from .canvas import Canvas, arc_point, font


# ---- slots: one image component each; the C++ side writes slot i into model kFirstModel + i ----------------------------
def slots():
    g = layout.geometry()
    out = []  # (name, x, y, w, h, initial image)
    for name, (cx, cy), _t, _u, _s, _r in g.GAUGES:
        out.append((name + "_ARC", cx + g.ARC_BOX[0], cy + g.ARC_BOX[1], g.ARC_BOX[2], g.ARC_BOX[3], IMG_BLANK))
        out.append((name + "_MARK", cx + g.ARC_BOX[0], cy + g.ARC_BOX[1], g.ARC_BOX[2], g.ARC_BOX[3], IMG_BLANK))
        x0 = cx + g.ARC_C[0] - 3 * g.BIG["cell"] // 2
        for k in range(3):
            out.append(("%s_BIG%d" % (name, k), x0 + k * g.BIG["cell"], cy + g.BIG_Y, g.BIG["cell"] * 3 // 2,
                        g.BIG["h"], IMG_BLANK))
        mx, my, mw, mh = g.MAX_BOX
        out.append((name + "_MAX", cx + mx, cy + my, mw, mh, IMG_BLANK))
        ax = cx + g.ARC_C[0]
        out.append((name + "_UNIT", ax - g.UNIT_BOX[0] // 2, cy + g.BIG_Y + g.BIG["h"] + 2, g.UNIT_BOX[0],
                    g.UNIT_BOX[1], IMG_BLANK))
        for end, ex in (("LO", ax - g.ARC_R), ("HI", ax + g.ARC_R)):
            out.append(("%s_%s" % (name, end), ex - g.SCALE_BOX[0] // 2, cy + g.SCALE_Y, g.SCALE_BOX[0], g.SCALE_BOX[1],
                        IMG_BLANK))
    gx, gy = g.G_CARD[0], g.G_CARD[1]
    for name, (bx, by, bw, bh) in (("G_BIG", g.G_BIG_BOX), ("G_LAT", g.G_LAT_BOX), ("G_LON", g.G_LON_BOX)):
        out.append((name, gx + bx, gy + by, bw, bh, IMG_BLANK))
    out.append(("G_DOT", gx + g.G_C[0] - g.G_BOX // 2, gy + g.G_C[1] - g.G_BOX // 2, g.G_BOX, g.G_BOX, IMG_BLANK))
    for i, (letter, x, w) in enumerate(g.GEAR_CELLS):
        out.append(("GEAR_" + letter, g.GEAR_CARD[0] + x, g.GEAR_CARD[1] + g.GEAR_Y, w, g.GEAR_H, IMG_GEAR + 2 * i))
    for name, (bx, by, bw, bh) in (("FUEL", g.FUEL_BOX), ("FUEL_UNIT", g.FUEL_UNIT_BOX)):
        out.append((name, g.FUEL_CARD[0] + bx, g.FUEL_CARD[1] + by, bw, bh, IMG_BLANK))
    return out


# ---- images ---------------------------------------------------------------------------------------------------------
def background(fp, lang):
    g = layout.geometry()
    tx = TEXTS[lang]["engine"]
    c = Canvas(g.W, g.H)
    f_title, f_unit, f_small = font(fp, g.TITLE_SIZE), font(fp, g.UNIT_SIZE), font(fp, g.SMALL_SIZE)
    for name, (cx, cy), _title, unit, scale, red in g.GAUGES:
        c.rrect(cx, cy, g.CARD_W, g.CARD_H, 12, CARD)
        c.text((cx + g.TITLE_POS[0], cy + g.TITLE_POS[1]), tx[name], f_title, TEXT2)
        ac = (cx + g.ARC_C[0], cy + g.ARC_C[1])
        c.arc(ac, g.ARC_R, g.ARC_W, 0, 1, TRACK)
        if red is not None:
            c.arc(ac, g.ARC_R + 4 + g.ARC_W * 5 / 9.0, g.ARC_W / 3.6, (red - scale[0]) / float(scale[1] - scale[0]), 1, RED, caps=False)
        c.text((cx + g.MAX_LABEL[0], cy + g.MAX_BOX[1] + g.MAX_LABEL[1]), "max", f_small, AMBER, g.MAX_LABEL[2])   # unit and scale ends are slots (units)
    gx, gy, gw, gh = g.G_CARD
    c.rrect(gx, gy, gw, gh, 12, CARD)
    gc = (gx + g.G_C[0], gy + g.G_C[1])
    for k in (1, 2, 3, 4):
        c.circle(gc, g.G_R * k / 4.0, None, outline=TRACK, width=1.5 if k == 4 else 1)
    c.line((gc[0] - g.G_R, gc[1]), (gc[0] + g.G_R, gc[1]), TRACK, 1)
    c.line((gc[0], gc[1] - g.G_R), (gc[0], gc[1] + g.G_R), TRACK, 1)
    if g.G_C[0] + g.G_R + 3 + 2.2 * g.SMALL_SIZE <= gw:   # ring labels right of the centre, or up the vertical axis
        c.text((gc[0] + g.G_R / 2.0 + 3, gc[1] - 3), "1 g", f_small, FAINT, "ld")
        c.text((gc[0] + g.G_R + 3, gc[1] - 3), "2 g", f_small, FAINT, "ld")
    else:
        c.text((gc[0] + 4, gc[1] - g.G_R / 2.0 + 2), "1g", f_small, FAINT, "la")
        c.text((gc[0] + 4, gc[1] - g.G_R + 2), "2g", f_small, FAINT, "la")
    bx, by, bw, bh = g.G_BIG_BOX
    c.text((gx + bx + bw + 4, gy + by + bh - 12), "g", f_unit, MUTED, "ls")
    for key, (lx, ly, _lw, lh) in (("LAT", g.G_LAT_BOX), ("LON", g.G_LON_BOX)):
        c.text((gx + lx - 6, gy + ly + lh - 5), tx[key], f_small, MUTED, "rs")
    c.text((gx + g.TITLE_POS[0], gy + g.TITLE_POS[1]), tx["G"], f_title, TEXT2)
    c.rrect(*g.GEAR_CARD, 12, CARD)
    c.rrect(*g.FUEL_CARD, 12, CARD)
    # fuel pump icon
    px, py = g.FUEL_CARD[0] + g.FUEL_ICON[0], g.FUEL_CARD[1] + g.FUEL_ICON[1]
    k = g.PUMP_K
    c.rrect(px - 8 * k, py - 11 * k, 12 * k, 22 * k, 2 * k, MUTED)
    c.rrect(px - 6 * k, py - 8 * k, 8 * k, 6 * k, 1 * k, CARD)
    c.line((px + 4 * k, py - 6 * k), (px + 8 * k, py - 3 * k), MUTED, 2 * k)
    c.line((px + 8 * k, py - 3 * k), (px + 8 * k, py + 7 * k), MUTED, 2 * k)
    c.line((px + 8 * k, py + 7 * k), (px + 5 * k, py + 7 * k), MUTED, 2 * k)
    return c.image()


def unit_label(fp, text):
    g = layout.geometry()
    c = Canvas(*g.UNIT_BOX)
    c.text((g.UNIT_BOX[0] / 2.0, g.UNIT_BOX[1] / 2.0), text, font(fp, g.UNIT_SIZE), MUTED, "mm")
    return c.image()


def number_image(fp, text, w, h, size, color, align):
    """A whole number as one picture: align "l" (left), "m" (centre) or "r" (right) in a w x h box."""
    c = Canvas(w, h)
    if text:
        x = {"l": 0, "m": w / 2.0, "r": w}[align]
        c.text((x, h / 2.0), text, font(fp, size), color, align + "m")
    return c.image()


def scale_values():
    """Every number a scale end can show (gauge_view.hpp): 0 and multiples of 50 (power / torque, scaleEnd) and the
    fixed coolant / oil ends in deg C and deg F (rounded like roundInt)."""
    vals = set(range(0, SCALENUM_MAX + 1, 50))
    for scale in [gauge[4] for gauge in layout.GAUGES if gauge[4]] + [WARM_OIL, WARM_COOLANT]:
        for c in scale:
            vals.add(c)
            vals.add(int(c * 1.8 + 32 + 0.5))
    return sorted(vals)


def g_text(v, sep):
    return ("%.2f" % (v / 100.0)).replace(".", sep)


def fuel_unit_label(fp, text):
    """The fuel unit, left aligned, so it sits right after the (right aligned) digits."""
    g = layout.geometry()
    w, h = g.FUEL_UNIT_BOX[2], g.FUEL_UNIT_BOX[3]
    c = Canvas(w, h)
    c.text((0, h / 2.0 + 1), text, font(fp, g.FUEL_UNIT_SIZE), TEXT2, "lm")
    return c.image()


def arc_frame(f, color, marker=False):
    g = layout.geometry()
    c = Canvas(g.ARC_BOX[2], g.ARC_BOX[3])
    ac = (g.ARC_C[0] - g.ARC_BOX[0], g.ARC_C[1] - g.ARC_BOX[1])
    if marker:
        a = arc_point(ac, g.ARC_R - g.ARC_W - 3, f)
        b = arc_point(ac, g.ARC_R + 6, f)
        c.line(a, b, AMBER, max(3, g.ARC_W / 3.0))
    elif f > 0:
        c.arc(ac, g.ARC_R, g.ARC_W, 0, f, color)
    return c.image()


def glyph(fp, spec, ch, variant, color):
    cell, h = spec["cell"], spec["h"]
    c = Canvas(cell * 3 // 2, h)
    if ch:
        x = cell / 2.0 + (cell / 2.0 if variant else 0)
        c.text((x, h / 2.0), ch, font(fp, spec["size"]), color, "mm")
    return c.image()


def dot_frame(ix, iy, color=ACCENT, light=ACCENT_LIGHT):
    g = layout.geometry()
    c = Canvas(g.G_BOX, g.G_BOX)
    o = g.G_BOX / 2.0
    p = (o + (ix - G_STEPS) * g.G_R / float(G_STEPS), o + (iy - G_STEPS) * g.G_R / float(G_STEPS))
    if (ix, iy) != (G_STEPS, G_STEPS):
        c.line((o, o), p, light, 2)
    c.circle(p, g.DOT_R, color)
    c.circle(p, g.DOT_R * 3 / 8.0, TEXT)
    return c.image()


def gear_cell(fp, text, w, lit, pill=PILL):
    g = layout.geometry()
    c = Canvas(w, g.GEAR_H)
    if lit:
        c.rrect(0, 0, w, g.GEAR_H, 10, pill)
    c.text((w / 2.0, g.GEAR_H / 2.0), text, font(fp, g.GEAR_SIZE if len(text) < 2 else g.GEAR_SIZE - 2), TEXT if lit else FAINT, "mm")
    return c.image()


def test_card(fp):
    """549x484 (the size of entry-aad's page image): a card with a frame, a diagonal and its size written on it."""
    w, h = 549, 484
    c = Canvas(w, h, scaled=False)
    c.rrect(0, 0, w, h, 16, CARD)
    c.d.rounded_rectangle([2 * SS, 2 * SS, (w - 2) * SS, (h - 2) * SS], radius=14 * SS, outline=ACCENT, width=4 * SS)
    c.line((20, 20), (w - 20, h - 20), TRACK, 3)
    c.text((w / 2.0, h / 2.0 - 20), "549 x 484", font(fp, 48), TEXT, "mm")
    c.text((w / 2.0, h / 2.0 + 30), "GAUGE APP test", font(fp, 22), AMBER, "mm")
    return c.image()


def make_icon():
    """63x54 RGBA row icon: a round gauge with a needle."""
    w, h = 63, 54
    c = Canvas(w, h, scaled=False)
    ink = (250, 250, 250, 248)
    cx, cy, r = 31.5, 29, 22
    c.d.arc([(cx - r) * SS, (cy - r) * SS, (cx + r) * SS, (cy + r) * SS], 150, 390, fill=ink, width=3 * SS)
    for k in range(7):
        a = math.radians(150 + k * 40)
        c.line((cx + math.cos(a) * (r - 4), cy + math.sin(a) * (r - 4)),
               (cx + math.cos(a) * (r - 9), cy + math.sin(a) * (r - 9)), ink, 2)
    a = math.radians(300)
    c.line((cx, cy), (cx + math.cos(a) * (r - 8), cy + math.sin(a) * (r - 8)), ink, 3)
    c.circle((cx, cy), 3.5, ink)
    return c.image()


def common_images(fp):
    """Frames that look the same in every colour: GaugeApp_frames.bin."""
    g = layout.geometry()
    imgs = {IMG_BLANK: Canvas(1, 1, scaled=False).image()}
    for li, lang in enumerate(UI_LANGS):
        imgs[engine_background(li)] = background(fp, lang)
    for k in range(ARC_STEPS + 1):
        imgs[IMG_MARK + k] = arc_frame(k / float(ARC_STEPS), ACCENT, marker=True)
    for variant in (0, 1):
        for gi, ch in enumerate(GLYPHS):               # 14 glyphs: ids stay below the next set (+ 16 * variant)
            ch = ch.strip()
            imgs[IMG_BIG + 16 * variant + gi] = glyph(fp, g.BIG, ch, variant, TEXT)
    mw, mh = g.MAX_BOX[2], g.MAX_BOX[3]
    for v in range(MAXNUM_MAX + 1):
        imgs[IMG_MAXNUM + v] = number_image(fp, str(v), mw, mh, g.MAX_SIZE, AMBER, "l")
    for v in scale_values():
        imgs[IMG_SCALENUM + v] = number_image(fp, str(v), g.SCALE_BOX[0], g.SCALE_BOX[1], g.SCALE_SIZE,
                                              g.SCALE_COLOR, "m")
    fw, fh = g.FUEL_BOX[2], g.FUEL_BOX[3]
    for v in range(FUELNUM_MAX + 1):
        imgs[IMG_FUELNUM + v] = number_image(fp, str(v), fw, fh, g.FUEL_SIZE, TEXT, "r")
    imgs[IMG_FUELNUM_NONE] = number_image(fp, "--", fw, fh, g.FUEL_SIZE, TEXT, "r")
    for s, sep in enumerate((",",)):            # decimal comma in every language (no "." sets)
        for v in range(GNUM_MAX + 1):
            imgs[IMG_GNUM + SEP_STRIDE * s + v] = number_image(fp, g_text(v, sep), g.G_BIG_BOX[2], g.G_BIG_BOX[3],
                                                               g.G_SIZE, TEXT, "m")
            imgs[IMG_LATNUM + SEP_STRIDE * s + v] = number_image(fp, g_text(v, sep), g.G_LAT_BOX[2], g.G_LAT_BOX[3],
                                                                 g.LAT_SIZE, AMBER, "l")
    imgs[IMG_GNUM_NONE] = number_image(fp, "-,--", g.G_BIG_BOX[2], g.G_BIG_BOX[3], g.G_SIZE, TEXT, "m")
    for i, u in enumerate(UNITS):
        imgs[IMG_UNIT + i] = unit_label(fp, u)
    for i, u in enumerate(("l", "gal")):
        imgs[IMG_FUEL_UNIT + i] = fuel_unit_label(fp, u)
    for i, (letter, _x, w) in enumerate(g.GEAR_CELLS):
        imgs[IMG_GEAR + 2 * i] = gear_cell(fp, letter, w, False)
    return imgs


def color_images(fp, color):
    """Frames drawn in a gauge colour: GaugeApp_frames_c<k>.bin (same ids in every colour)."""
    g = layout.geometry()
    _name, main, light, pill = color
    imgs = {}
    for k in range(ARC_STEPS + 1):
        imgs[IMG_ARC + k] = arc_frame(k / float(ARC_STEPS), main)
    for i, (letter, _x, w) in enumerate(g.GEAR_CELLS):
        imgs[IMG_GEAR + 2 * i + 1] = gear_cell(fp, letter, w, True, pill)
    dw = g.GEAR_CELLS[3][2]
    for n in range(1, 9):
        imgs[IMG_GEAR + 10 + n] = gear_cell(fp, "D%d" % n, dw, True, pill)
    for iy in range(2 * G_STEPS + 1):
        for ix in range(2 * G_STEPS + 1):
            imgs[IMG_DOT + iy * (2 * G_STEPS + 1) + ix] = dot_frame(ix, iy, main, light)
    return imgs
