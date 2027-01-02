#!/usr/bin/env python3
"""How much blue-ish night light can a colour pair lose before it stops being readable?

    python3 night.py "#EDE6D6" "#0E2C21" --require 75

Contrast comes from apca.py, which matches a published reference. The light figure is an ESTIMATE:
a textbook curve for the eye's melanopsin cells and typical phone colours, not your screen measured.
Compare two palettes with it. Don't quote it as lux or as an effect on sleep.
"""
import argparse, math, sys
from apca import _check_level, _hex_to_rgb, lc

INK = 0.10   # share of the screen that is text; override with --ink
PRIMARIES = {"r": (613.0, 17.0), "g": (533.0, 25.0), "b": (465.0, 16.0)}  # nm centre, spread
WAVES = range(380, 781)


def _melanopsin(nm, peak=480.0):
    """Govardovskii et al. (2000) visual-pigment template. Leaves out the eye's lens, so it peaks
    near 480 nm where the CIE curve peaks at 490."""
    x = peak / nm
    a = 0.8795 + 0.0459 * math.exp(-((peak - 300.0) ** 2) / 11940.0)
    alpha = 1.0 / (math.exp(69.7 * (a - x)) + math.exp(28.0 * (0.922 - x)) + math.exp(-14.9 * (1.104 - x)) + 0.674)
    beta = 0.26 * math.exp(-(((nm - (189.0 + 0.315 * peak)) / (-40.5 + 0.195 * peak)) ** 2))
    return alpha + beta


def _weight(channel):
    mid, spread = PRIMARIES[channel]
    glow = [math.exp(-0.5 * ((nm - mid) / spread) ** 2) for nm in WAVES]
    eye = [1.019 * math.exp(-0.5 * ((nm - 559.0) / 42.0) ** 2) for nm in WAVES]
    return (sum(g * _melanopsin(nm) for g, nm in zip(glow, WAVES)), sum(g * e for g, e in zip(glow, eye)))


_W = {c: _weight(c) for c in "rgb"}
_WHITE = sum(w[0] for w in _W.values()) / sum(w[1] for w in _W.values())


def light(colour):
    """Estimated night light from a full screen of this colour. White is 1, black is 0."""
    lin = [v / 12.92 if v <= 0.04045 else ((v + 0.055) / 1.055) ** 2.4
           for v in (c / 255 for c in _hex_to_rgb(colour))]
    seen = sum(v * _W[c][1] for v, c in zip(lin, "rgb"))
    if seen <= 1e-9:
        return 0.0
    ratio = sum(v * _W[c][0] for v, c in zip(lin, "rgb")) / seen / _WHITE
    return ratio * (0.2126 * lin[0] + 0.7152 * lin[1] + 0.0722 * lin[2])


def page(text, bg, ink=INK):
    return ink * light(text) + (1 - ink) * light(bg)


def _filtered(colour, f):
    return "#%02x%02x%02x" % tuple(round(c * k) for c, k in zip(_hex_to_rgb(colour), f))


def best_filter(text, bg, require, ink=INK):
    """The filter (red, green, blue shares) that removes most light and still clears `require`."""
    steps = [i / 20 for i in range(21)]
    best = None
    for r in (1.0, 0.8, 0.6):
        for g in steps:
            for b in steps:
                t, k = _filtered(text, (r, g, b)), _filtered(bg, (r, g, b))
                if abs(lc(t, k)) >= require:
                    p = page(t, k, ink)
                    if best is None or p < best[0]:
                        best = (p, (r, g, b), t, k)
    return best


def main():
    p = argparse.ArgumentParser(description="How dark can this pair go at night and stay readable?")
    p.add_argument("text"); p.add_argument("bg")
    p.add_argument("--require", type=float, default=75, help="contrast (Lc) to keep, default 75")
    p.add_argument("--ink", type=float, default=INK, help="share of the screen that is text, default 0.10")
    a = p.parse_args()
    try:
        _check_level(a.require)
        if not 0 <= a.ink <= 1:
            raise ValueError("--ink must be between 0 and 1")
        now, start = page(a.text, a.bg, a.ink), abs(lc(a.text, a.bg))
    except ValueError as e:
        print(f"night.py: error: {e}", file=sys.stderr); sys.exit(2)
    print(f"now        Lc {start:.1f}, estimated night light {now:.4f} (full white screen = 1)")
    best = best_filter(a.text, a.bg, a.require, a.ink)
    if best is None:
        print(f"no filter  this pair doesn't reach Lc {a.require:g}, so there's nothing to spare"); sys.exit(1)
    cut = "all of it" if best[0] <= 1e-9 else f"{now / best[0]:.1f}x less"
    print(f"could be   {best[2]} on {best[3]}, Lc {abs(lc(best[2], best[3])):.1f}, {cut}")


if __name__ == "__main__":
    main()
