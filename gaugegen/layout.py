# SPDX-License-Identifier: PolyForm-Noncommercial-1.0.0
"""Geometry of the screens (design pixels) and the screen resolutions. A resolution draws one of the layouts (the
960 x 400 "wide" design, or the 760 x 446 "compact" one of 6.5" screens), scaled by SCALE and placed at (ox, oy) in
the plugin state; configure() picks one. SCALE and the layout are read when a picture is drawn or saved (geometry(),
sc()), so one run can generate every resolution in turn."""

from dataclasses import dataclass
from .base import FAINT, MUTED

# ---- resolutions -----------------------------------------------------------------------------------------------------

# The panel modes of the head units (docs/EntryNav2/System.md: the EntryNav2 panel driver has 800x480, 1280x480 and
# 1440x540; the HMI also knows 1280x720 / 1920x720, but no unit drives them). The plugin state is about 30 x 10 px
# smaller than the panel (1250 x 470 measured at 1280x480). Each resolution draws one of the LAYOUTS below, scaled by
# its scale and placed at (ox, oy).
#   resolution: (layout, scale, ox, oy, verified in a car)
SCREEN_PRESETS = {
    "800x480": ("compact", 1.0, 20, 10, False),   # 760 x 446 of ~770 x 470 (6.5" screens): its own layout
    "1280x480": ("wide", 1.15, 73, 4, True),       # 1104 x 460 of ~1250 x 470 (EntryNav2 F40, car-verified)
    "1440x540": ("wide", 1.30, 81, 5, False),      # 1248 x 520 of ~1410 x 530 (10.25" screens)
}
DEFAULT_SCREEN = "1280x480"                       # its files are the ones in plugin/ (committed)
SCALE = SCREEN_PRESETS[DEFAULT_SCREEN][1]
LAYOUT = SCREEN_PRESETS[DEFAULT_SCREEN][0]


def configure(screen, scale=None):
    """Switches to a resolution (or a --scale override); returns its (ox, oy)."""
    global SCALE, LAYOUT
    LAYOUT, preset_scale, ox, oy, _verified = SCREEN_PRESETS[screen]
    SCALE = scale if scale is not None else preset_scale
    return ox, oy


def sc(v):
    """Design pixels -> pixels on the car."""
    return int(round(v * SCALE))


# ---- the engine screen's layouts (design pixels) ----------------------------------------------------------------------
# Every size and position of the engine screen, per layout. Screens 1..4 take the gauge pieces (arcs, big digits, the
# g-meter) from here too, since their frames are shared. Read through geometry() when drawing, never imported by
# value: configure() picks the layout of each resolution in turn.
@dataclass(frozen=True)
class Geometry:
    W: int                                        # the design's size: scaled by SCALE on the car
    H: int
    CARD_W: int
    CARD_H: int
    GAUGES: tuple                                 # name, card origin, title, unit, fixed scale or None, red zone from
    ARC_C: tuple                                  # arc centre inside a card
    ARC_R: int
    ARC_W: float
    BIG: dict                                     # big digits: cell width, image height, font size
    BIG_Y: int                                    # top of the big number inside a card
    UNIT_BOX: tuple                               # unit label image (w, h)
    MAX_BOX: tuple                                # x, y, w, h inside a card: the max number (amber, left aligned)
    SCALE_BOX: tuple                              # w, h: a scale-end number, centred under the arc's end
    SCALE_Y: int                                  # top of the scale-end numbers
    MAX_SIZE: int                                 # font sizes ...
    SCALE_SIZE: int
    FUEL_SIZE: int
    G_SIZE: int
    LAT_SIZE: int
    TITLE_SIZE: int
    UNIT_SIZE: int
    SMALL_SIZE: int
    FUEL_UNIT_SIZE: int
    GEAR_SIZE: int
    TITLE_POS: tuple                              # card title
    MAX_LABEL: tuple                              # "max": x, y below MAX_BOX top, anchor
    DOT_R: float                                  # g-meter dot radius
    PUMP_K: float                                 # fuel pump icon size factor
    SCALE_COLOR: tuple                            # scale-end colour
    G_CARD: tuple
    G_C: tuple                                    # g-meter centre inside the card
    G_R: int                                      # 2 g radius
    G_BOX: int
    G_BIG_BOX: tuple                              # x, y, w, h
    G_LAT_BOX: tuple
    G_LON_BOX: tuple
    GEAR_CARD: tuple
    GEAR_CELLS: tuple                             # letter, x, width inside the card
    GEAR_Y: int
    GEAR_H: int
    FUEL_CARD: tuple
    FUEL_ICON: tuple                              # centre of the pump icon inside the fuel card
    FUEL_BOX: tuple                               # x, y, w, h: the fuel number, right aligned
    FUEL_UNIT_BOX: tuple                          # x, y, w, h: the unit, left aligned, right after the number

    @property
    def ARC_BOX(self):                            # x, y, w, h inside a card
        return (self.ARC_C[0] - self.ARC_R - 8, self.ARC_C[1] - self.ARC_R - 8, 2 * self.ARC_R + 16, self.ARC_R + 18)


GAUGE_NAMES = (  # name, title, unit, fixed scale (lo, hi) or None (scale set by the app), red zone from
    ("COOLANT", "P\u0142yn ch\u0142odniczy", "\u00b0C", (50, 130), 115),
    ("OIL", "Olej silnikowy", "\u00b0C", (50, 150), 135),
    ("POWER", "Moc", "KM", None, None),
    ("TORQUE", "Moment obrotowy", "Nm", None, None),
)


def gauges(origins):
    """GAUGES of a layout: GAUGE_NAMES with the card origins."""
    return tuple((n, o, t, u, s, r) for (n, t, u, s, r), o in zip(GAUGE_NAMES, origins))


LAYOUTS = {
    # 960 x 400: the design of 1280x480 and 1440x540
    "wide": Geometry(
        W=960, H=400, CARD_W=290, CARD_H=192, GAUGES=gauges(((0, 0), (0, 208), (670, 0), (670, 208))),
        ARC_C=(145, 126), ARC_R=78, ARC_W=9, BIG=dict(cell=30, h=52, size=46), BIG_Y=80, UNIT_BOX=(60, 20),
        MAX_BOX=(52, 160, 50, 22), SCALE_BOX=(44, 18), SCALE_Y=126 + 8,
        MAX_SIZE=16, SCALE_SIZE=13, FUEL_SIZE=24, G_SIZE=46, LAT_SIZE=16,
        TITLE_SIZE=17, UNIT_SIZE=15, SMALL_SIZE=13, FUEL_UNIT_SIZE=17, GEAR_SIZE=30,
        TITLE_POS=(16, 12), MAX_LABEL=(16, 2, "la"), DOT_R=8, PUMP_K=1.0, SCALE_COLOR=FAINT,
        G_CARD=(305, 0, 350, 300), G_C=(175, 120), G_R=86, G_BOX=196,
        G_BIG_BOX=(175 - 60, 214, 120, 52), G_LAT_BOX=(92, 274, 50, 22), G_LON_BOX=(244, 274, 50, 22),
        GEAR_CARD=(305, 316, 230, 84), GEAR_CELLS=(("P", 10, 38), ("R", 52, 38), ("N", 94, 38), ("D", 136, 84)),
        GEAR_Y=14, GEAR_H=56,
        FUEL_CARD=(543, 316, 112, 84), FUEL_ICON=(22, 42), FUEL_BOX=(36, 26, 44, 32),
        FUEL_UNIT_BOX=(36 + 44 + 4, 33, 28, 22)),
    # 760 x 446, unscaled: 800x480 (6.5" screens). The same pieces in narrower cards, with bigger digits, fonts and
    # arcs than the wide design scaled down would have (#12; the engine screen as in #3, tried on a 6.5" unit).
    "compact": Geometry(
        W=760, H=446, CARD_W=262, CARD_H=218, GAUGES=gauges(((0, 0), (0, 228), (498, 0), (498, 228))),
        ARC_C=(131, 150), ARC_R=100, ARC_W=15, BIG=dict(cell=42, h=70, size=66), BIG_Y=72, UNIT_BOX=(70, 26),
        MAX_BOX=(64, 184, 70, 30), SCALE_BOX=(56, 26), SCALE_Y=150 + 6,
        MAX_SIZE=26, SCALE_SIZE=21, FUEL_SIZE=38, G_SIZE=50, LAT_SIZE=22,
        TITLE_SIZE=24, UNIT_SIZE=22, SMALL_SIZE=21, FUEL_UNIT_SIZE=26, GEAR_SIZE=38,
        TITLE_POS=(14, 10), MAX_LABEL=(14, 15.0, "lm"), DOT_R=11, PUMP_K=1.4, SCALE_COLOR=MUTED,
        G_CARD=(270, 0, 220, 300), G_C=(110, 132), G_R=80, G_BOX=2 * 80 + 28,
        G_BIG_BOX=(110 - 75, 214, 150, 54), G_LAT_BOX=(46, 268, 54, 28), G_LON_BOX=(166, 268, 52, 28),
        GEAR_CARD=(270, 308, 220, 66), GEAR_CELLS=(("P", 8, 44), ("R", 54, 44), ("N", 100, 44), ("D", 146, 66)),
        GEAR_Y=6, GEAR_H=54,
        FUEL_CARD=(270, 382, 220, 64), FUEL_ICON=(40, 32), FUEL_BOX=(62, 10, 80, 44),
        FUEL_UNIT_BOX=(146, 18, 50, 32)),
}


def geometry():
    """The engine screen's layout of the resolution configure() picked."""
    return LAYOUTS[LAYOUT]


GAUGES = LAYOUTS["wide"].GAUGES                   # names, units and scales: the same in every layout
POWER_SCALE_MIN, TORQUE_SCALE_MIN = 150, 250     # KM / Nm: the scale starts here and grows with the recorded max
ARC_STEPS = 60                                    # frames 0..60
G_STEPS = 10                                      # dot grid: -10..10 per axis, 0.2 g per step

WARM_OIL, WARM_COOLANT, WARM_TARGET = (0, 140), (0, 120), 80   # deg C: warm-up arcs, oil "warm" from 80
