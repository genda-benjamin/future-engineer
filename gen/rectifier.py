#!/usr/bin/env python3
"""
Sheet 02 figure: half-wave rectifier with an LC filter.

Reads the reduced LTspice export (data/*.csv, produced by reduce_data.py) and
the numbers it measured (data/rectifier_stats.json). Nothing here is invented:

    python gen/rectifier.py  ->  assets/gen/rectifier.svg
"""
import json
from pathlib import Path

import pandas as pd
import numpy as np

from svgkit import head, path, f, write_svg

ROOT = Path(__file__).resolve().parent.parent
start = pd.read_csv(ROOT / "data" / "rectifier_startup.csv")
zoom = pd.read_csv(ROOT / "data" / "rectifier_steady.csv")
st = json.loads((ROOT / "data" / "rectifier_stats.json").read_text(encoding="utf-8"))

W, H = 720, 520

# ---------------------------------------------------------------- geometry
X0, X1 = 96.0, 668.0
A_Y0, A_Y1 = 66.0, 268.0
B_Y0, B_Y1 = 336.0, 470.0

A_LO, A_HI = -16.0, 16.0
B_LO, B_HI = 7.00, 8.35

T_END = 200.0
Z_T0, Z_T1 = 180.0, 200.0


def xa(t):
    return X0 + t / T_END * (X1 - X0)


def xb(t):
    return X0 + (t - Z_T0) / (Z_T1 - Z_T0) * (X1 - X0)


def ya(v):
    return A_Y0 + (A_HI - v) / (A_HI - A_LO) * (A_Y1 - A_Y0)


def yb(v):
    return B_Y0 + (B_HI - v) / (B_HI - B_LO) * (B_Y1 - B_Y0)


s = head(
    W, H,
    "Half-wave rectifier with an LC filter: start-up and steady-state ripple",
    f"Top: 200 ms of a 15 volt peak, 50 hertz sine into a diode, 100 millihenry "
    f"inductor, 1000 microfarad capacitor and 100 ohm load. The output settles at "
    f"{st['vdc']} volts DC. Bottom: a 20 ms zoom showing {st['vpp']} volts "
    f"peak-to-peak ripple at 50 hertz, with the diode conduction intervals shaded.",
)
a = s.append

a(f'<defs><clipPath id="cA"><rect x="{X0}" y="{A_Y0}" width="{X1 - X0}" '
  f'height="{A_Y1 - A_Y0}"/></clipPath>'
  f'<clipPath id="cB"><rect x="{X0}" y="{B_Y0}" width="{X1 - X0}" '
  f'height="{B_Y1 - B_Y0}"/></clipPath></defs>')

# ---------------------------------------------------------------- titles
a(f'<text class="ttl" x="{X0}" y="{A_Y0 - 32}">A · START-UP — SETTLES IN '
  f'{st["settle_ms"]:.0f} ms</text>')
a(f'<text class="ttl" x="{X1}" y="{A_Y0 - 32}" text-anchor="end">'
  f'LTSPICE .TRAN · {st["samples"]:,} SAMPLES</text>')
a(f'<text class="ttl" x="{X0}" y="{B_Y0 - 16}">B · STEADY STATE  20 ms ZOOM</text>')

# ---------------------------------------------------------------- panel A
for v in (-15, -10, -5, 0, 5, 10, 15):
    y = ya(v)
    cls = "grid maj" if v == 0 else "grid"
    a(f'<line class="{cls}" x1="{X0}" y1="{y:.1f}" x2="{X1}" y2="{y:.1f}"/>')
    a(f'<line class="tick" x1="{X0 - 6}" y1="{y:.1f}" x2="{X0}" y2="{y:.1f}"/>')
    a(f'<text x="{X0 - 10}" y="{y + 4:.1f}" text-anchor="end">{v}</text>')

for t in (0, 50, 100, 150, 200):
    x = xa(t)
    a(f'<line class="grid" x1="{x:.1f}" y1="{A_Y0}" x2="{x:.1f}" y2="{A_Y1}"/>')

# axis frame
a(f'<line class="axis" x1="{X0}" y1="{A_Y0}" x2="{X0}" y2="{A_Y1}"/>')
a(f'<line class="axis" x1="{X0}" y1="{A_Y1}" x2="{X1}" y2="{A_Y1}"/>')

# settle marker
xs = xa(st["settle_ms"])
a(f'<line class="fcline" x1="{xs:.1f}" y1="{A_Y0}" x2="{xs:.1f}" y2="{A_Y1}"/>')

yv = ya(st["vdc"])
a(f'<line class="lvl" x1="{X0}" y1="{yv:.1f}" x2="{X1}" y2="{yv:.1f}"/>')
a(f'<text class="note" x="{X1 - 4}" y="{yv - 7:.1f}" text-anchor="end">'
  f'V dc = {st["vdc"]} V</text>')

# traces
a(f'<g clip-path="url(#cA)">')
a(f'<path class="sig" d="{path([(xa(t), ya(v)) for t, v in zip(start.t_ms, start.v_in)])}"/>')
a(f'<path class="sig2" d="{path([(xa(t), ya(v)) for t, v in zip(start.t_ms, start.v_out)])}"/>')
a('</g>')

# ---------------------------------------------------------------- panel B
for v in (7.0, 7.5, 8.0):
    y = yb(v)
    a(f'<line class="grid maj" x1="{X0}" y1="{y:.1f}" x2="{X1}" y2="{y:.1f}"/>')
    a(f'<line class="tick" x1="{X0 - 6}" y1="{y:.1f}" x2="{X0}" y2="{y:.1f}"/>')
    a(f'<text x="{X0 - 10}" y="{y + 4:.1f}" text-anchor="end">{v:.1f}</text>')

for t in (180, 185, 190, 195, 200):
    x = xb(t)
    a(f'<line class="grid" x1="{x:.1f}" y1="{B_Y0}" x2="{x:.1f}" y2="{B_Y1}"/>')
    a(f'<line class="tick" x1="{x:.1f}" y1="{B_Y1}" x2="{x:.1f}" y2="{B_Y1 + 6}"/>')
    a(f'<text x="{x:.1f}" y="{B_Y1 + 20}" text-anchor="middle">{t:.0f}</text>')

a(f'<line class="axis" x1="{X0}" y1="{B_Y0}" x2="{X0}" y2="{B_Y1}"/>')
a(f'<line class="axis" x1="{X0}" y1="{B_Y1}" x2="{X1}" y2="{B_Y1}"/>')

# shade the intervals where the output is still rising: the inductor is
# delivering more charge than the resistor removes. (Shading "diode conducts"
# is ambiguous here - the inductor keeps the diode on past the input peak.)
rising = np.gradient(zoom.v_out.to_numpy()) > 0
t = zoom.t_ms.to_numpy()
runs, i = [], 0
while i < len(rising):
    if rising[i]:
        j = i
        while j + 1 < len(rising) and rising[j + 1]:
            j += 1
        runs.append((t[i], t[j]))
        i = j + 1
    else:
        i += 1

for t0, t1 in runs:
    x0, x1 = xb(t0), xb(t1)
    if x1 - x0 < 1:
        x1 = x0 + 1
    a(f'<rect class="band" x="{x0:.1f}" y="{B_Y0}" width="{x1 - x0:.1f}" '
      f'height="{B_Y1 - B_Y0}"/>')

# ripple envelope
a(f'<line class="dimh" x1="{X0}" y1="{yb(st["vmax"]):.1f}" x2="{X1}" y2="{yb(st["vmax"]):.1f}"/>')
a(f'<line class="dimh" x1="{X0}" y1="{yb(st["vmin"]):.1f}" x2="{X1}" y2="{yb(st["vmin"]):.1f}"/>')

a(f'<g clip-path="url(#cB)">')
a(f'<path class="sig2" d="{path([(xb(t_), yb(v)) for t_, v in zip(zoom.t_ms, zoom.v_out)])}"/>')
a('</g>')

a(f'<text class="note" x="{X0 + 8}" y="{B_Y0 + 15}">'
  f'ripple {st["vpp"]} Vpp at {st["f_ripple"]:.0f} Hz</text>')
a(f'<text class="note" x="{X1 - 4}" y="{B_Y0 + 15}" text-anchor="end">'
  f'shaded: output still rising — L delivering</text>')

# ---------------------------------------------------------------- legends
a(f'<g class="note">')
a(f'<line x1="{X0}" y1="{A_Y1 + 22}" x2="{X0 + 24}" y2="{A_Y1 + 22}" class="sig" '
  f'stroke-dasharray="5 4"/>')
a(f'<text x="{X0 + 32}" y="{A_Y1 + 26}">V in · 15 Vpk · 50 Hz</text>')
a(f'<line x1="{X0 + 190}" y1="{A_Y1 + 22}" x2="{X0 + 214}" y2="{A_Y1 + 22}" class="sig2"/>')
a(f'<text x="{X0 + 222}" y="{A_Y1 + 26}">V out · after L and C</text>')
a('</g>')

a(f'<text class="lbf" x="{(X0 + X1) / 2:.0f}" y="{H - 12}" text-anchor="middle">'
  f'TIME  ms</text>')

a('</svg>')
write_svg(s, "rectifier.svg")
