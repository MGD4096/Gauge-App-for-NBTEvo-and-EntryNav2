# SPDX-License-Identifier: PolyForm-Noncommercial-1.0.0
"""Screens 1..4 (Driving, Fuel and trip, Performance, Warm-up): layout, slots, SCREEN_LIST and their frames."""

import math
from dataclasses import dataclass
from typing import Callable, Optional
from .base import AMBER, CARD, FAINT, MUTED, RED, TEXT, TEXT2, TRACK
from . import layout
from .layout import WARM_COOLANT, WARM_OIL, WARM_TARGET
from .ids import (ANGLE_MAX, BDEC_STRIDE, DEC_STRIDE, IMG_ADEC, IMG_ANGLE, IMG_BDEC, IMG_BG_S, IMG_BNONE,
    IMG_BRKBAR, IMG_CHART, IMG_GASBAR, IMG_GEAR2, IMG_PCT, IMG_SARROW, IMG_SHIFT, IMG_STATUS, IMG_STYLE, IMG_TCINT,
    IMG_TCNONE, IMG_TDEC, IMG_TINT, IMG_TNONE, IMG_TSINT, IMG_TTIME, IMG_WDONE, IMG_WHEEL, IMG_WPROG, IMG_WSTATUS,
    STATUS_LANG_STRIDE, TINT_MAX, TSINT_MAX, TSINT_MIN, WARM_STEPS)
from .texts import TEXTS, UI_LANGS
from .canvas import Canvas, font
from .engine import number_image

# Frame counts the C++ side knows (gauge_ids.hpp): the same in every layout.
BAR = dict(steps=40)                              # throttle / brake bar
CHART = dict(steps=20, n=30)                      # history bars
STYLE = dict(steps=20)                            # driving style bars
WHEEL_STEPS = 72                                  # 5 degree frames
FUEL_UNITS = {"INST": "l/100 km", "BCAVG": "l/100 km", "AVGSPD": "km/h", "RANGE": "km", "TANK": "l", "USED": "l"}
PERF_UNITS = {"P60": "s", "P80": "s", "PBRK": "m", "PQ": "s", "MAXLAT": "g", "MAXBRK": "g"}


@dataclass(frozen=True)
class ScreensLayout:
    """Screens 1..4 of one layout (design pixels, like the engine screen; layout.SCREEN_PRESETS picks it). Cards:
    (key, x, y, w, h); number boxes: dict(w, h, size). Their gauge pieces (arcs, big digits, the g-meter) are the
    engine screen's (layout.geometry())."""
    TILE: dict                                    # tile numbers (white, left aligned)
    BIGN: dict                                    # big numbers (white, centred)
    AMB: dict                                     # small amber numbers (best 0-100)
    PCT: dict                                     # throttle / brake %
    ANG: dict                                     # steering angle
    BAR: tuple                                    # throttle / brake bar: w, h
    CHART: tuple                                  # history bars: w, h, x step
    STYLE: tuple                                  # driving style bars: w, h
    WHEEL: int                                    # steering wheel box
    STATUS_BOX: tuple
    STATUS_SIZE: int
    WSTATUS_BOX: tuple
    WSTATUS_SIZE: int
    WPROG_BOX: tuple
    TITLE_SIZE: int                               # card titles, units, small captions
    UNIT_SIZE: int
    SMALL_SIZE: int
    NARROW: int                                   # a tile narrower than this has its unit on a second line
    NARROW_TITLE_SIZE: int                        # and this title size
    # Driving
    DRV_CARDS: tuple
    DRV_BAR_Y: int                                # top of the bars, of the % under them
    DRV_PCT_Y: int
    DRV_G_C: tuple                                # g-meter centre (same radius / dot frames as the engine screen)
    DRV_G_BIG_Y: int
    DRV_MAXROW: tuple                             # label + number pairs: key, number x, y
    DRV_WHEEL: tuple                              # x, y of the steering wheel
    DRV_ANG: tuple                                # x, y of the angle box (number right-aligned, "°" after it): it
                                                  # keeps ~30 px from the card's right edge (car photo: 165 too close)
    DRV_GEAR: tuple                               # x, y of the gear (60 x 60), of the shift arrow (40 x 40)
    DRV_SHIFT: tuple
    # Fuel and trip
    FUEL_CARDS: tuple
    FUEL_INST: tuple                              # x, y of the big number, of the l/h tile
    FUEL_LPH: tuple
    FUEL_CHART: tuple                             # x, y of the first bar
    FUEL_TRIP_AVG: tuple
    FUEL_TRIP_AVG_CAPTION: tuple                  # its caption: x, y from the number's left / middle
    FUEL_TRIP_TIME_X: int                         # x of the trip time in the "This trip" card (distance at 14)
    FUEL_STYLE: tuple                             # x of the bars in the card, y of the first, row step
    # Performance
    PERF_CARDS: tuple
    PERF_P0100: tuple                             # x, y of the big number, of the best time
    PERF_BEST: tuple
    # Warm-up
    WARM_GAUGES: tuple                            # card origins of the oil and coolant gauges
    WARM_MAX_DX: int                              # the target number right of the "max" position (a longer label)
    WARM_MID: tuple
    WARM_ROWS: tuple                              # y in the middle card: status, progress, its caption, run time
                                                  # caption, run time, ETA caption, ETA
    WARM_TILES: tuple

    def card(self, cards, key):
        return next(c for c in cards if c[0] == key)


SCREEN_LAYOUTS = {
    "wide": ScreensLayout(
        TILE=dict(w=130, h=40, size=30), BIGN=dict(w=260, h=90, size=80), AMB=dict(w=90, h=26, size=20),
        PCT=dict(w=100, h=34, size=26), ANG=dict(w=110, h=36, size=28), BAR=(40, 290), CHART=(8, 150, 10),
        STYLE=(180, 10), WHEEL=130, STATUS_BOX=(430, 36), STATUS_SIZE=24, WSTATUS_BOX=(322, 32), WSTATUS_SIZE=22,
        WPROG_BOX=(322, 14), TITLE_SIZE=15, UNIT_SIZE=15, SMALL_SIZE=13, NARROW=200, NARROW_TITLE_SIZE=15,
        DRV_CARDS=(("GAS", 0, 0, 110, 400), ("BRAKE", 120, 0, 110, 400), ("G", 240, 0, 420, 400),
                   ("WHEEL", 670, 0, 290, 190), ("LOAD", 670, 200, 200, 200), ("GEAR", 880, 200, 80, 200)),
        DRV_BAR_Y=40, DRV_PCT_Y=350, DRV_G_C=(240 + 210, 0 + 165), DRV_G_BIG_Y=284,
        DRV_MAXROW=(("LEFT", 295, 352), ("RIGHT", 398, 352), ("ACC", 501, 352), ("BRK", 604, 352)),
        DRV_WHEEL=(670 + 20, 0 + 45), DRV_ANG=(670 + 140, 0 + 90), DRV_GEAR=(880 + 10, 200 + 60),
        DRV_SHIFT=(880 + 20, 200 + 140),
        FUEL_CARDS=(("INST", 0, 0, 300, 250), ("HIST", 310, 0, 330, 250), ("BCAVG", 650, 0, 145, 120),
                    ("AVGSPD", 805, 0, 145, 120), ("RANGE", 650, 130, 145, 120), ("TANK", 805, 130, 145, 120),
                    ("TRIP", 0, 260, 300, 140), ("USED", 310, 260, 330, 140), ("STYLE", 650, 260, 300, 140)),
        FUEL_INST=(20, 55), FUEL_LPH=(20, 190), FUEL_CHART=(325, 45), FUEL_TRIP_AVG=(325, 200),
        FUEL_TRIP_AVG_CAPTION=(140, 0), FUEL_TRIP_TIME_X=170,
        FUEL_STYLE=(100, 50, 28),
        PERF_CARDS=(("P0100", 0, 0, 460, 250), ("P60", 480, 0, 230, 120), ("P80", 720, 0, 230, 120),
                    ("PBRK", 480, 130, 230, 120), ("PQ", 720, 130, 230, 120), ("STATUS", 0, 260, 460, 140),
                    ("MAXLAT", 480, 260, 230, 140), ("MAXBRK", 720, 260, 230, 140)),
        PERF_P0100=(100, 55), PERF_BEST=(230, 200),
        WARM_GAUGES=((0, 0), (0, 208)), WARM_MAX_DX=12, WARM_MID=(305, 0, 350, 400),
        WARM_ROWS=(44, 96, 124, 168, 190, 278, 300),
        WARM_TILES=(("EXT", 670, 0, 140, 192), ("INT", 820, 0, 140, 192), ("EVAP", 670, 208, 140, 192),
                    ("BATT", 820, 208, 140, 192))),
    # 760 x 446, unscaled (800x480): the same cards in fewer, narrower columns, the texts about 25 % bigger on the
    # screen than the wide design scaled down; the gauge pieces are the compact engine screen's (bigger arcs and
    # digits), so the cards around them are wider.
    "compact": ScreensLayout(
        TILE=dict(w=104, h=40, size=30), BIGN=dict(w=220, h=86, size=74), AMB=dict(w=90, h=26, size=20),
        PCT=dict(w=80, h=34, size=26), ANG=dict(w=96, h=36, size=28), BAR=(40, 318), CHART=(5, 150, 7),
        STYLE=(136, 10), WHEEL=110, STATUS_BOX=(340, 36), STATUS_SIZE=21, WSTATUS_BOX=(180, 30), WSTATUS_SIZE=17,
        WPROG_BOX=(180, 14), TITLE_SIZE=17, UNIT_SIZE=16, SMALL_SIZE=15, NARROW=200, NARROW_TITLE_SIZE=15,
        DRV_CARDS=(("GAS", 0, 0, 86, 446), ("BRAKE", 94, 0, 86, 446), ("G", 188, 0, 296, 362),
                   ("WHEEL", 492, 0, 268, 188), ("LOAD", 492, 196, 268, 250), ("GEAR", 188, 370, 296, 76)),
        DRV_BAR_Y=44, DRV_PCT_Y=400, DRV_G_C=(188 + 148, 142), DRV_G_BIG_Y=240,
        DRV_MAXROW=(("LEFT", 188 + 82, 300), ("RIGHT", 188 + 232, 300), ("ACC", 188 + 82, 330),
                    ("BRK", 188 + 232, 330)),
        DRV_WHEEL=(492 + 12, 0 + 56), DRV_ANG=(492 + 268 - 30 - 96, 0 + 70), DRV_GEAR=(188 + 296 - 16 - 60, 370 + 8),
        DRV_SHIFT=(188 + 296 - 16 - 60 - 56, 370 + 18),
        FUEL_CARDS=(("INST", 0, 0, 236, 270), ("HIST", 244, 0, 236, 270), ("BCAVG", 488, 0, 132, 131),
                    ("AVGSPD", 628, 0, 132, 131), ("RANGE", 488, 139, 132, 131), ("TANK", 628, 139, 132, 131),
                    ("TRIP", 0, 278, 236, 168), ("USED", 244, 278, 236, 168), ("STYLE", 488, 278, 272, 168)),
        FUEL_INST=(8, 60), FUEL_LPH=(15, 214), FUEL_CHART=(244 + 14, 56), FUEL_TRIP_AVG=(244 + 14, 228),
        FUEL_TRIP_AVG_CAPTION=(0, -34), FUEL_TRIP_TIME_X=124, FUEL_STYLE=(118, 62, 34),
        PERF_CARDS=(("P0100", 0, 0, 368, 270), ("P60", 376, 0, 188, 131), ("P80", 572, 0, 188, 131),
                    ("PBRK", 376, 139, 188, 131), ("PQ", 572, 139, 188, 131), ("STATUS", 0, 278, 368, 168),
                    ("MAXLAT", 376, 278, 188, 168), ("MAXBRK", 572, 278, 188, 168)),
        PERF_P0100=(74, 60), PERF_BEST=(184, 214),
        WARM_GAUGES=((0, 0), (0, 228)), WARM_MAX_DX=34, WARM_MID=(270, 0, 208, 446),
        WARM_ROWS=(48, 106, 134, 186, 210, 310, 334),
        WARM_TILES=(("EXT", 486, 0, 133, 218), ("INT", 627, 0, 133, 218), ("EVAP", 486, 228, 133, 218),
                    ("BATT", 627, 228, 133, 218))),
}


def screens_layout():
    """Screens 1..4 in the layout of the resolution layout.configure() picked."""
    return SCREEN_LAYOUTS[layout.LAYOUT]


def tile_num_xy(x, y, w, h):
    """Where a tile's number goes: bottom left of the card."""
    return x + 14, y + h - 14 - screens_layout().TILE["h"]


def drv_slots():
    g, s = layout.geometry(), screens_layout()
    bw, bh = s.BAR
    out = []
    for key, x, y, w, h in s.DRV_CARDS[:2]:
        out.append((key + "_BAR", x + (w - bw) // 2, y + s.DRV_BAR_Y, bw, bh))
        out.append((key + "_PCT", x + (w - s.PCT["w"]) // 2, y + s.DRV_PCT_Y, s.PCT["w"], s.PCT["h"]))
    gc = s.DRV_G_C
    out.append(("G_DOT", gc[0] - g.G_BOX // 2, gc[1] - g.G_BOX // 2, g.G_BOX, g.G_BOX))
    out.append(("G_BIG", gc[0] - g.G_BIG_BOX[2] // 2, s.DRV_G_BIG_Y, g.G_BIG_BOX[2], g.G_BIG_BOX[3]))
    for key, mx, my in s.DRV_MAXROW:
        out.append(("MAX_" + key, mx, my, g.G_LAT_BOX[2], g.G_LAT_BOX[3]))
    out.append(("WHEEL",) + s.DRV_WHEEL + (s.WHEEL, s.WHEEL))
    ax, ay = s.DRV_ANG
    out.append(("ANGLE", ax, ay, s.ANG["w"], s.ANG["h"]))
    out.append(("STEER_DIR", ax + s.ANG["w"] - 30, ay + s.ANG["h"] + 2, 30, s.ANG["h"]))   # under the number
    _k, lx, ly, lw, _lh = s.card(s.DRV_CARDS, "LOAD")
    lcx = lx + lw // 2                            # arc centre of the load card
    out.append(("LOAD_ARC", lcx - g.ARC_C[0] + g.ARC_BOX[0], ly + g.ARC_BOX[1], g.ARC_BOX[2], g.ARC_BOX[3]))
    x0 = lcx - 3 * g.BIG["cell"] // 2
    for k in range(3):
        out.append(("LOAD_BIG%d" % k, x0 + k * g.BIG["cell"], ly + g.BIG_Y, g.BIG["cell"] * 3 // 2, g.BIG["h"]))
    out.append(("GEAR",) + s.DRV_GEAR + (60, 60))
    out.append(("SHIFT",) + s.DRV_SHIFT + (40, 40))
    return out


def fuel_slots():
    s = screens_layout()
    t, cw, ch, step = s.TILE, s.CHART[0], s.CHART[1], s.CHART[2]
    out = [("INST",) + s.FUEL_INST + (s.BIGN["w"], s.BIGN["h"]), ("INST_LPH",) + s.FUEL_LPH + (t["w"], t["h"])]
    for i in range(CHART["n"]):
        out.append(("BAR%d" % i, s.FUEL_CHART[0] + i * step, s.FUEL_CHART[1], cw, ch))
    out.append(("TRIP_AVG",) + s.FUEL_TRIP_AVG + (t["w"], t["h"]))
    for key, x, y, w, h in s.FUEL_CARDS[2:6]:
        out.append((key,) + tile_num_xy(x, y, w, h) + (t["w"], t["h"]))
    _k, x, y, w, h = s.card(s.FUEL_CARDS, "TRIP")
    out.append(("TRIP_KM",) + tile_num_xy(x, y, w, h) + (t["w"], t["h"]))
    out.append(("TRIP_TIME", s.FUEL_TRIP_TIME_X, y + h - 14 - t["h"], t["w"], t["h"]))
    out.append(("USED",) + tile_num_xy(*s.card(s.FUEL_CARDS, "USED")[1:]) + (t["w"], t["h"]))
    _k, x, y, _w, _h = s.card(s.FUEL_CARDS, "STYLE")
    sx, sy, sstep = s.FUEL_STYLE
    for i in range(3):
        out.append(("STYLE%d" % i, x + sx, y + sy + i * sstep, s.STYLE[0], s.STYLE[1]))
    return out


def perf_slots():
    g, s = layout.geometry(), screens_layout()
    t = s.TILE
    out = [("P0100",) + s.PERF_P0100 + (s.BIGN["w"], s.BIGN["h"]), ("BEST",) + s.PERF_BEST + (s.AMB["w"], s.AMB["h"])]
    for key, x, y, w, h in s.PERF_CARDS[1:5]:
        out.append((key,) + tile_num_xy(x, y, w, h) + (t["w"], t["h"]))
    _k, x, y, w, h = s.card(s.PERF_CARDS, "STATUS")
    out.append(("STATUS", x + 14, y + 38, s.STATUS_BOX[0], s.STATUS_BOX[1]))
    out.append(("LIVE", x + 14, y + h - 14 - t["h"], t["w"], t["h"]))
    for key, x, y, w, h in s.PERF_CARDS[6:]:
        out.append((key, x + 14, y + h - 14 - g.G_BIG_BOX[3], g.G_BIG_BOX[2], g.G_BIG_BOX[3]))
    return out


def gauge_slots(prefix, cx, cy):
    """The 9 slots of a gauge card at (cx, cy), in gaugeCard order (as on the engine screen)."""
    g = layout.geometry()
    out = [(prefix + "_ARC", cx + g.ARC_BOX[0], cy + g.ARC_BOX[1], g.ARC_BOX[2], g.ARC_BOX[3]),
           (prefix + "_MARK", cx + g.ARC_BOX[0], cy + g.ARC_BOX[1], g.ARC_BOX[2], g.ARC_BOX[3])]
    x0 = cx + g.ARC_C[0] - 3 * g.BIG["cell"] // 2
    for k in range(3):
        out.append(("%s_BIG%d" % (prefix, k), x0 + k * g.BIG["cell"], cy + g.BIG_Y, g.BIG["cell"] * 3 // 2,
                    g.BIG["h"]))
    mx, my, mw, mh = g.MAX_BOX
    out.append((prefix + "_MAX", cx + mx + screens_layout().WARM_MAX_DX, cy + my, mw, mh))
    ax = cx + g.ARC_C[0]
    out.append((prefix + "_UNIT", ax - g.UNIT_BOX[0] // 2, cy + g.BIG_Y + g.BIG["h"] + 2, g.UNIT_BOX[0],
                g.UNIT_BOX[1]))
    for end, ex in (("LO", ax - g.ARC_R), ("HI", ax + g.ARC_R)):
        out.append(("%s_%s" % (prefix, end), ex - g.SCALE_BOX[0] // 2, cy + g.SCALE_Y, g.SCALE_BOX[0],
                    g.SCALE_BOX[1]))
    return out


def warm_slots():
    g, s = layout.geometry(), screens_layout()
    t = s.TILE
    mx, my, mw, mh = s.WARM_MID
    status, progress, _pcap, _rcap, runtime, _ecap, eta = s.WARM_ROWS
    (ox, oy), (cx, cy) = s.WARM_GAUGES
    out = gauge_slots("OIL", ox, oy) + gauge_slots("COOLANT", cx, cy)
    out.append(("STATUS", mx + 14, my + status, s.WSTATUS_BOX[0], s.WSTATUS_BOX[1]))
    out.append(("PROGRESS", mx + 14, my + progress, s.WPROG_BOX[0], s.WPROG_BOX[1]))
    out.append(("RUNTIME", mx + 14, my + runtime, t["w"], t["h"]))
    out.append(("ETA", mx + 14, my + eta, t["w"], t["h"]))
    for key, x, y, w, h in s.WARM_TILES:            # value in the middle of the tile (centred pictures)
        out.append((key, x + (w - t["w"]) // 2, y + (h - t["h"]) // 2 + 14, t["w"], t["h"]))
        if key != "BATT":
            out.append((key + "_UNIT", x + w - 10 - g.UNIT_BOX[0], y + 34, g.UNIT_BOX[0], g.UNIT_BOX[1]))
    return out


@dataclass(frozen=True)
class Screen:
    """One screen: everything every stage needs about it. A new screen is one more entry in SCREEN_LIST (plus its
    slot list, drawing, its title in every TEXTS block and the C++ compute* / kScreenDescs row); the XML, the
    header, the texts and the checks iterate over the list."""
    key: str                                       # C++ name prefix in gauge_ids.hpp ("" for the engine screen)
    state: int                                     # hmiState
    action: int                                    # hmiAction that opens it (its settings page button)
    text_model: int                                # textIdModel of its title
    text_id: int                                   # its title in the text DB
    slots: Optional[Callable[[], list]]            # slot list; None: the engine screen (slots())


# Screen k = SCREEN_LIST[k], in the order of the C++ eng::Screen enum. The engine screen is state 10, the target of
# the menu row; its menuTitle is the row's TITLE (see header()).
SCREEN_LIST = [
    Screen("", 10, 8, 80, 260, None),
    Screen("Drv", 14, 9, 81, 261, drv_slots),
    Screen("Fuel", 15, 11, 82, 262, fuel_slots),
    Screen("Perf", 16, 13, 83, 263, perf_slots),
    Screen("Warm", 17, 19, 84, 264, warm_slots),
]


def card_title(c, fp, x, y, text, w=None):
    s = screens_layout()
    narrow = w is not None and w < s.NARROW
    c.text((x + 14, y + 12), text, font(fp, s.NARROW_TITLE_SIZE if narrow else s.TITLE_SIZE), TEXT2)


def card_unit(c, fp, x, y, w, h, unit):
    """A tile's unit: top right on the title line; on narrow tiles a second line under the title."""
    s = screens_layout()
    if w < s.NARROW:
        c.text((x + 14, y + 12 + s.TITLE_SIZE + 7), unit, font(fp, s.SMALL_SIZE), MUTED, "la")
    else:
        c.text((x + w - 14, y + 12), unit, font(fp, s.UNIT_SIZE), MUTED, "ra")


def drv_background(c, fp, tx):
    g, s = layout.geometry(), screens_layout()
    f_small, f_unit = font(fp, s.SMALL_SIZE), font(fp, s.UNIT_SIZE)
    for key, x, y, w, h in s.DRV_CARDS:
        c.rrect(x, y, w, h, 12, CARD)
        card_title(c, fp, x, y, tx[key])
    for key, x, y, w, h in s.DRV_CARDS[:2]:
        c.rrect(x + (w - s.BAR[0]) // 2, y + s.DRV_BAR_Y, s.BAR[0], s.BAR[1], 8, TRACK)
    gc = s.DRV_G_C
    for k in (1, 2, 3, 4):
        c.circle(gc, g.G_R * k / 4.0, None, outline=TRACK, width=1.5 if k == 4 else 1)
    c.line((gc[0] - g.G_R, gc[1]), (gc[0] + g.G_R, gc[1]), TRACK, 1)
    c.line((gc[0], gc[1] - g.G_R), (gc[0], gc[1] + g.G_R), TRACK, 1)
    c.text((gc[0] + g.G_R + 3, gc[1] - 3), "2 g", f_small, FAINT, "ld")
    c.text((gc[0] + g.G_BIG_BOX[2] // 2 + 4, s.DRV_G_BIG_Y + g.G_BIG_BOX[3] - 12), "g", f_unit, MUTED, "ls")
    for key, mx, my in s.DRV_MAXROW:
        c.text((mx - 4, my + g.G_LAT_BOX[3] - 5), tx[key], f_small, MUTED, "rs")
    ax, ay = s.DRV_ANG
    c.text((ax + s.ANG["w"] + 2, ay + s.ANG["h"] / 2.0), "°", f_unit, MUTED, "lm")
    _k, lx, ly, lw, _lh = s.card(s.DRV_CARDS, "LOAD")
    lc = (lx + lw // 2, ly + g.ARC_C[1])
    c.arc(lc, g.ARC_R, g.ARC_W, 0, 1, TRACK)
    c.text((lc[0], ly + g.BIG_Y + g.BIG["h"] + 12), "%", f_unit, MUTED, "mm")
    c.text((lc[0] - g.ARC_R, ly + g.SCALE_Y + 9), "0", f_small, FAINT, "mm")
    c.text((lc[0] + g.ARC_R, ly + g.SCALE_Y + 9), "100", f_small, FAINT, "mm")


def fuel_background(c, fp, tx):
    s = screens_layout()
    t = s.TILE
    f_small, f_unit = font(fp, s.SMALL_SIZE), font(fp, s.UNIT_SIZE)
    for key, x, y, w, h in s.FUEL_CARDS:
        c.rrect(x, y, w, h, 12, CARD)
        card_title(c, fp, x, y, tx[key] + (" (l/100 km)" if key == "HIST" else ""), w)
        if key in FUEL_UNITS and key != "INST":
            card_unit(c, fp, x, y, w, h, FUEL_UNITS[key])
    ix, iy = s.FUEL_INST
    c.text((ix + s.BIGN["w"] // 2, iy + s.BIGN["h"] + 14), "l/100 km", f_unit, MUTED, "mm")
    lx, ly = s.FUEL_LPH
    c.text((lx + 70, ly + t["h"] / 2.0), "l/h", f_unit, MUTED, "lm")
    cx, cy = s.FUEL_CHART
    _k, hx, _hy, hw, _hh = s.card(s.FUEL_CARDS, "HIST")
    c.line((cx - 3, cy + s.CHART[1]), (cx - 3 + s.CHART[2] * CHART["n"], cy + s.CHART[1]), TRACK, 1)
    c.text((hx + hw - 12, cy), "20", f_small, FAINT, "ra")
    tax, tay = s.FUEL_TRIP_AVG
    cdx, cdy = s.FUEL_TRIP_AVG_CAPTION
    c.text((tax + cdx, tay + t["h"] / 2.0 + cdy), tx["TRIPAVG"] + "  l/100 km", f_small, MUTED, "lm")
    # "This trip": the units as captions over the two values (next to them they ran into each other)
    _k, x, y, _w, _h = s.card(s.FUEL_CARDS, "TRIP")
    c.text((x + 14, y + 40), "km", f_small, MUTED, "la")
    c.text((s.FUEL_TRIP_TIME_X, y + 40), tx["TIME"] + " (h:mm)", f_small, MUTED, "la")
    _k, x, y, _w, _h = s.card(s.FUEL_CARDS, "STYLE")
    sx, sy, step = s.FUEL_STYLE
    for i, k in enumerate(("STA", "STB", "STS")):
        c.text((x + 14, y + sy + 5 + i * step), tx[k], f_small, TEXT2, "lm")
        c.rrect(x + sx, y + sy + i * step, s.STYLE[0], s.STYLE[1], 5, TRACK)


def perf_background(c, fp, tx):
    g, s = layout.geometry(), screens_layout()
    t = s.TILE
    f_small, f_unit = font(fp, s.SMALL_SIZE), font(fp, s.UNIT_SIZE)
    for key, x, y, w, h in s.PERF_CARDS:
        c.rrect(x, y, w, h, 12, CARD)
        card_title(c, fp, x, y, tx[key], w)
        if key in PERF_UNITS:
            if key.startswith("MAX"):
                c.text((x + 14 + g.G_BIG_BOX[2] + 6, y + h - 26), "g", f_unit, MUTED, "ls")
            else:
                card_unit(c, fp, x, y, w, h, PERF_UNITS[key])
    px, py = s.PERF_P0100
    c.text((px + s.BIGN["w"] // 2, py + s.BIGN["h"] + 14), "s", f_unit, MUTED, "mm")
    bx, by = s.PERF_BEST
    c.text((bx - 4, by + s.AMB["h"] / 2.0), tx["BEST"], f_small, AMBER, "rm")
    _k, x, y, _w, h = s.card(s.PERF_CARDS, "STATUS")
    c.text((x + 14 + 70, y + h - 14 - t["h"] / 2.0), "s", f_unit, MUTED, "lm")


def warm_background(c, fp, lang):
    g, s = layout.geometry(), screens_layout()
    t = s.TILE
    wt = TEXTS[lang]["warm"]
    f_small, f_unit, f_title = font(fp, s.SMALL_SIZE), font(fp, s.UNIT_SIZE), font(fp, g.TITLE_SIZE)
    for key, (cx, cy), scale, target in (("OIL", s.WARM_GAUGES[0], WARM_OIL, WARM_TARGET),
                                         ("COOLANT", s.WARM_GAUGES[1], WARM_COOLANT, None)):
        c.rrect(cx, cy, g.CARD_W, g.CARD_H, 12, CARD)
        c.text((cx + g.TITLE_POS[0], cy + g.TITLE_POS[1]), wt[key], f_title, TEXT2)
        ac = (cx + g.ARC_C[0], cy + g.ARC_C[1])
        c.arc(ac, g.ARC_R, g.ARC_W, 0, 1, TRACK)
        if target is not None:   # as the engine screen's red zone
            c.arc(ac, g.ARC_R + 4 + g.ARC_W * 5 / 9.0, g.ARC_W / 3.6, (target - scale[0]) / float(scale[1] - scale[0]),
                  1, (99, 153, 34, 255), caps=False)
            c.text((cx + g.MAX_LABEL[0], cy + g.MAX_BOX[1] + g.MAX_LABEL[1]), wt["TARGET"], font(fp, g.SMALL_SIZE),
                   AMBER, g.MAX_LABEL[2])
    mx, my, mw, mh = s.WARM_MID
    _status, progress, pcap, rcap, runtime, ecap, eta = s.WARM_ROWS
    c.rrect(mx, my, mw, mh, 12, CARD)
    card_title(c, fp, mx, my, wt["WARM"])
    c.rrect(mx + 14, my + progress, s.WPROG_BOX[0], s.WPROG_BOX[1], 7, TRACK)
    c.text((mx + 14, my + pcap), wt["PROG"], f_small, MUTED, "la")
    c.text((mx + 14, my + rcap), wt["RUN"], f_small, TEXT2, "la")
    c.text((mx + 14 + 90, my + runtime + t["h"] / 2.0), "h:mm", f_small, MUTED, "lm")
    c.text((mx + 14, my + ecap), wt["ETA"], f_small, TEXT2, "la")
    c.text((mx + 14 + 70, my + eta + t["h"] / 2.0), "min", f_unit, MUTED, "lm")
    for key, x, y, w, h in s.WARM_TILES:
        c.rrect(x, y, w, h, 12, CARD)
        card_title(c, fp, x, y, wt[key], w)
        if key == "BATT":
            c.text((x + 14, y + 12 + s.TITLE_SIZE + 7), "%", f_small, MUTED, "la")


def s_background(fp, screen, lang):
    g = layout.geometry()
    tx = TEXTS[lang]["screens"]
    c = Canvas(g.W, g.H)
    if screen == 1:
        drv_background(c, fp, tx)
    elif screen == 2:
        fuel_background(c, fp, tx)
    elif screen == 4:
        warm_background(c, fp, lang)
    else:
        perf_background(c, fp, tx)
    return c.image()


def dec_text(v10, sep):
    return ("%d%s%d" % (v10 // 10, sep, v10 % 10))


def bar_frame(level, steps, w, h, color, radius, vertical=True):
    c = Canvas(w, h)
    if level > 0:
        if vertical:
            fh = h * level / float(steps)
            c.rrect(0, h - fh, w, fh, min(radius, fh / 2.0), color)
        else:
            fw = w * level / float(steps)
            c.rrect(0, 0, fw, h, min(radius, fw / 2.0, h / 2.0), color)
    return c.image()


def wheel_frame(k):
    size = screens_layout().WHEEL
    c = Canvas(size, size)
    o = size / 2.0
    r = size / 2.0 - 8
    c.circle((o, o), r, None, outline=TEXT2, width=8)
    a = math.radians(k * 5)
    def rot(x, y):
        return (o + x * math.cos(a) - y * math.sin(a), o + x * math.sin(a) + y * math.cos(a))
    c.line(rot(-r, 6), rot(r, 6), TEXT2, 8)
    c.line(rot(0, 6), rot(0, r), TEXT2, 8)
    c.circle(rot(0, -r), 7, AMBER)
    return c.image()


def status_image(fp, text):
    s = screens_layout()
    c = Canvas(*s.STATUS_BOX)
    c.text((0, s.STATUS_BOX[1] / 2.0), text, font(fp, s.STATUS_SIZE), TEXT, "lm")
    return c.image()


def screen_images(fp):
    """Colour-independent frames of screens 1..3: GaugeApp_frames_s.bin."""
    sl = screens_layout()
    imgs = {}
    for s in range(1, len(SCREEN_LIST)):
        for li, lang in enumerate(UI_LANGS):
            imgs[IMG_BG_S + len(UI_LANGS) * (s - 1) + li] = s_background(fp, s, lang)
    for v in range(TSINT_MIN, TSINT_MAX + 1):
        imgs[IMG_TSINT + v - TSINT_MIN] = number_image(fp, str(v), sl.TILE["w"], sl.TILE["h"], sl.TILE["size"], TEXT,
                                                       "m")
    for v in range(101):
        imgs[IMG_TCINT + v] = number_image(fp, str(v), sl.TILE["w"], sl.TILE["h"], sl.TILE["size"], TEXT, "m")
    imgs[IMG_TCNONE] = number_image(fp, "--", sl.TILE["w"], sl.TILE["h"], sl.TILE["size"], TEXT, "m")
    for lv in range(WARM_STEPS + 1):
        imgs[IMG_WPROG + lv] = bar_frame(lv, WARM_STEPS, sl.WPROG_BOX[0], sl.WPROG_BOX[1], AMBER, 7, False)
    imgs[IMG_WDONE] = bar_frame(WARM_STEPS, WARM_STEPS, sl.WPROG_BOX[0], sl.WPROG_BOX[1], (99, 153, 34, 255), 7, False)
    for li, lang in enumerate(UI_LANGS):
        for k, t in enumerate(TEXTS[lang]["warm_status"]):
            c = Canvas(*sl.WSTATUS_BOX)
            c.text((0, sl.WSTATUS_BOX[1] / 2.0), t, font(fp, sl.WSTATUS_SIZE), TEXT, "lm")
            imgs[IMG_WSTATUS + STATUS_LANG_STRIDE * li + k] = c.image()
    for si, sep in enumerate((",",)):          # decimal comma in every language (no "." sets)
        for v in range(1000):
            imgs[IMG_TDEC + DEC_STRIDE * si + v] = number_image(fp, dec_text(v, sep), sl.TILE["w"], sl.TILE["h"],
                                                                sl.TILE["size"], TEXT, "l")
        for v in range(500):
            imgs[IMG_BDEC + BDEC_STRIDE * si + v] = number_image(fp, dec_text(v, sep), sl.BIGN["w"], sl.BIGN["h"],
                                                                 sl.BIGN["size"], TEXT, "m")
            imgs[IMG_ADEC + BDEC_STRIDE * si + v] = number_image(fp, dec_text(v, sep) + " s", sl.AMB["w"], sl.AMB["h"],
                                                                 sl.AMB["size"], AMBER, "l")
    for v in range(TINT_MAX + 1):
        imgs[IMG_TINT + v] = number_image(fp, str(v), sl.TILE["w"], sl.TILE["h"], sl.TILE["size"], TEXT, "l")
    for m in range(600):
        imgs[IMG_TTIME + m] = number_image(fp, "%d:%02d" % (m // 60, m % 60), sl.TILE["w"], sl.TILE["h"],
                                           sl.TILE["size"], TEXT, "l")
    imgs[IMG_TNONE] = number_image(fp, "--", sl.TILE["w"], sl.TILE["h"], sl.TILE["size"], TEXT, "l")
    imgs[IMG_BNONE] = number_image(fp, "--", sl.BIGN["w"], sl.BIGN["h"], sl.BIGN["size"], TEXT, "m")
    for v in range(101):
        imgs[IMG_PCT + v] = number_image(fp, "%d%%" % v, sl.PCT["w"], sl.PCT["h"], sl.PCT["size"], TEXT, "m")
    for a in range(ANGLE_MAX + 1):                 # one set for both directions; the arrow tells left / right
        imgs[IMG_ANGLE + a] = number_image(fp, str(a), sl.ANG["w"], sl.ANG["h"], sl.ANG["size"], TEXT, "r")
    for i, ch in enumerate(("◀", "▶")):
        imgs[IMG_SARROW + i] = number_image(fp, ch, 30, sl.ANG["h"], 22, AMBER, "m")
    for k in range(WHEEL_STEPS):
        imgs[IMG_WHEEL + k] = wheel_frame(k)
    for lv in range(BAR["steps"] + 1):
        imgs[IMG_BRKBAR + lv] = bar_frame(lv, BAR["steps"], sl.BAR[0], sl.BAR[1], RED, 8)
    for lv in range(STYLE["steps"] + 1):
        imgs[IMG_STYLE + lv] = bar_frame(lv, STYLE["steps"], sl.STYLE[0], sl.STYLE[1], (99, 153, 34, 255), 5, False)
    for i, ch in enumerate(("▲", "▼")):
        imgs[IMG_SHIFT + i] = number_image(fp, ch, 40, 40, 30, AMBER, "m")
    for li, lang in enumerate(UI_LANGS):
        for k, t in enumerate(TEXTS[lang]["perf_status"]):
            imgs[IMG_STATUS + STATUS_LANG_STRIDE * li + k] = status_image(fp, t)
    return imgs


def screen_color_images(fp, color):
    """Frames of screens 1..3 drawn in a gauge colour (added to GaugeApp_frames_c<k>.bin)."""
    _name, main, _light, pill = color
    sl = screens_layout()
    imgs = {}
    for lv in range(BAR["steps"] + 1):
        imgs[IMG_GASBAR + lv] = bar_frame(lv, BAR["steps"], sl.BAR[0], sl.BAR[1], main, 8)
    for lv in range(CHART["steps"] + 1):
        imgs[IMG_CHART + lv] = bar_frame(lv, CHART["steps"], sl.CHART[0], sl.CHART[1], main, 3)
    for i, t in enumerate(["P", "R", "N", "D"] + ["D%d" % n for n in range(1, 9)] + ["--"]):
        c = Canvas(60, 60)
        if t != "--":
            c.rrect(0, 0, 60, 60, 12, pill)
        c.text((30, 30), t, font(fp, 30 if len(t) < 2 else 26), TEXT if t != "--" else FAINT, "mm")
        imgs[IMG_GEAR2 + i] = c.image()
    return imgs
