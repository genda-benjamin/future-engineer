#!/usr/bin/env python3
"""
Shared chrome for the generated plots.

Every figure on the site is drawn by one of the scripts in this folder, and
they all import this file. That is why the four sheets look like they were
drawn by the same hand: one style block, one grid, one accent colour.

The style block lives *inside* each SVG (not in the page CSS) because the
figures are embedded with <img>, which is an isolated document and cannot
see the page's variables.

    from svgkit import STYLE, head, path, f
"""
from pathlib import Path


STYLE = """<style>
  svg { color-scheme: light dark; }
  text { font-family: ui-monospace, "JetBrains Mono", Consolas, monospace;
         font-size: 11px; fill: #5C6672; }
  .ttl  { font-size: 10.5px; letter-spacing: .16em; fill: #8A9299; }
  .lbf  { font-size: 10px; letter-spacing: .12em; fill: #8A9299; }
  .note { font-size: 10px; letter-spacing: .03em; fill: #6B7480; }
  .grid { stroke: #7C8794; stroke-opacity: .22; stroke-width: .7; }
  .grid.maj { stroke-opacity: .42; }
  .axis { stroke: #6B7480; stroke-width: 1.1; fill: none; }
  .tick { stroke: #6B7480; stroke-width: .9; }
  .ideal { fill: none; stroke: #3F4854; stroke-width: 1.7;
           stroke-linejoin: round; stroke-linecap: round; }
  .asym  { fill: none; stroke: #6B7480; stroke-width: 1;
           stroke-dasharray: 5 4; stroke-opacity: .8; }
  .sig   { fill: none; stroke: #9AA5B1; stroke-width: 1.3;
           stroke-linejoin: round; stroke-linecap: round; }
  .sig2  { fill: none; stroke: #B23A0E; stroke-width: 1.9;
           stroke-linejoin: round; stroke-linecap: round; }
  .lvl   { fill: none; stroke: #B23A0E; stroke-width: .8;
           stroke-dasharray: 3 3; stroke-opacity: .55; }
  .band  { fill: #B23A0E; fill-opacity: .08; }
  .meas  { fill: #B23A0E; }
  .measl { fill: #B23A0E; font-size: 10px; letter-spacing: .12em; }
  .fcline { stroke: #B23A0E; stroke-width: 1; stroke-dasharray: 2 4;
            stroke-opacity: .85; }
  .dim   { fill: none; stroke: #6B7480; stroke-width: .9; }
  .dimh  { fill: none; stroke: #6B7480; stroke-width: .7; stroke-dasharray: 2 4; }
  @media (prefers-color-scheme: dark) {
    text { fill: #8E9AA6; }
    .ttl, .lbf { fill: #6E7A86; }
    .note { fill: #8E9AA6; }
    .axis, .tick { stroke: #7C8794; }
    .ideal { stroke: #C8D1DA; }
    .asym, .dim { stroke: #8E9AA6; }
    .dimh { stroke: #6E7A86; }
    .sig { stroke: #6E7A86; }
    .sig2 { stroke: #F97316; }
    .meas { fill: #F97316; }
    .measl { fill: #F97316; }
    .fcline, .lvl { stroke: #F97316; }
    .band { fill: #F97316; }
  }
</style>"""


def head(w, h, title, desc):
    """Opening <svg>, its accessible title/desc, and the shared style block."""
    return [
        f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {w} {h}" '
        f'width="100%" role="img" aria-labelledby="t d">',
        f'<title id="t">{title}</title>',
        f'<desc id="d">{desc}</desc>',
        STYLE,
    ]


def path(pts, close=False):
    d = "M " + " L ".join(f"{x:.1f} {y:.1f}" for x, y in pts)
    return d + (" Z" if close else "")


def f(x, d=1):
    return f"{x:.{d}f}"


def write_svg(lines, name):
    """Join the fragments and drop the file next to the other generated art."""
    out = Path(__file__).resolve().parent.parent / "assets" / "gen" / name
    out.parent.mkdir(parents=True, exist_ok=True)
    out.write_text("\n".join(lines) + "\n", encoding="utf-8")
    print(f"wrote {out}  ({out.stat().st_size / 1024:.1f} kB)")
