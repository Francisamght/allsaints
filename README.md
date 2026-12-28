# All Saints

A website of the saints of every Christian tradition: their lives, their legends and their feast days. 500 saints, with menus for religion or tradition, patronage, country, calling, era and month of feast.

## Build the site

Needs Python 3.12 or newer, nothing else.

    python build.py

Then open `site/index.html`.

## What is where

- `data/saints.json`: the saints. Edit this, then build again.
- `data/all-saints.xlsx`: the same saints as a spreadsheet, a longer reference list, and the source of every feast day. Rebuild it with `python make_excel.py` (needs openpyxl).
- `src/`: the style, the script and the finished artwork.
- `art/`: the programs that make the artwork. Only needed to change it (numpy, scipy, Pillow and Microsoft Edge).

## State of the facts

Feast days were compared with published calendars. Most other facts come from Wikipedia and still need checking.
