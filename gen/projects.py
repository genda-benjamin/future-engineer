#!/usr/bin/env python3
"""
Render the project list on projects/index.html from data/projects.csv.

The page shell (header, title block, tabs) is written by hand; only the block
between the two markers is generated. That keeps the design editable and the
list scalable — ten entries or ten thousand, the markup is the same.

    python gen/projects.py

Rows are grouped by year, newest first, and ordered by id descending inside a
year, so the sheet finished today sits at the top of the stack.
"""
import csv
import html
from collections import defaultdict
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
SOURCE = ROOT / "data" / "projects.csv"
PAGE = ROOT / "projects" / "index.html"
BEGIN = "<!-- projects:begin -->"
END = "<!-- projects:end -->"


def plural(n, one, many):
    return f"{n} {one if n == 1 else many}"


def main():
    with SOURCE.open(encoding="utf-8") as fh:
        rows = [r for r in csv.DictReader(fh) if r.get("id")]

    by_year = defaultdict(list)
    for row in rows:
        by_year[int(row["year"])].append(row)

    out = []
    years = sorted(by_year, reverse=True)

    # jump bar, only worth its own line when there is more than one year
    if len(years) > 1:
        links = "".join(
            f'<a href="#y{y}">{y} <span aria-hidden="true">·</span> '
            f'{len(by_year[y])}</a>'
            for y in years
        )
        out.append(f'<nav class="jump" aria-label="Jump to year">{links}</nav>')

    for year in years:
        group = sorted(by_year[year], key=lambda r: r["id"], reverse=True)
        out.append(
            f'<p class="pgroup" id="y{year}">'
            f'<span class="pgroup__n">{year}</span>'
            f'<span>{plural(len(group), "sheet", "sheets")}</span></p>'
        )
        out.append('<ol class="plist">')
        for r in group:
            out.append(
                f'  <li><a href="{html.escape(r["file"], quote=True)}">'
                f'<span class="pnum">{html.escape(r["id"])}</span>'
                f'<span><span class="ptitle">{html.escape(r["title"])}</span>'
                f'<span class="psum">{html.escape(r["summary"])}</span></span>'
                f'<span class="pmeta">{html.escape(r["meta"])}</span>'
                f'</a></li>'
            )
        out.append("</ol>")

    if not rows:
        out.append('<p class="fig__cap"><b>EMPTY</b><span>No rows in '
                   '<code>data/projects.csv</code> yet.</span></p>')

    block = "\n".join(out)

    page = PAGE.read_text(encoding="utf-8")
    head, rest = page.split(BEGIN, 1)
    _, tail = rest.split(END, 1)
    PAGE.write_text(f"{head}{BEGIN}\n{block}\n{END}{tail}", encoding="utf-8")

    print(f"{PAGE.relative_to(ROOT)}: {plural(len(rows), 'project', 'projects')} "
          f"across {plural(len(years), 'year', 'years')}")


if __name__ == "__main__":
    main()
