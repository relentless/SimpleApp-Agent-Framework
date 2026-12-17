#!/usr/bin/env python3
"""Draw an app's PNG icons from its icons/icon.svg on a background colour.

    python3 tools/make_icons.py path/to/app "#0b3f97"

Needs Playwright with Chromium (see tests/README.md).
"""
import pathlib, sys
from playwright.sync_api import sync_playwright


def make(app, colour):
    icons = pathlib.Path(app) / 'icons'
    svg = (icons / 'icon.svg').read_text(encoding='utf-8')
    with sync_playwright() as p:
        browser = p.chromium.launch()
        for name, size, radius, scale in (('icon-512', 512, 22, 100), ('icon-192', 192, 22, 100), ('maskable-512', 512, 0, 80)):
            page = browser.new_page(viewport={'width': size, 'height': size})
            page.set_content(f'<style>body{{margin:0}}div{{width:100vw;height:100vh;background:{colour};border-radius:{radius}%;display:grid;place-items:center}}'
                             f'svg{{width:{scale}%;height:{scale}%}}</style><div>{svg}</div>')
            page.screenshot(path=str(icons / f'{name}.png'), omit_background=True)
        browser.close()


if __name__ == '__main__':
    if len(sys.argv) != 3:
        sys.exit(__doc__)
    make(*sys.argv[1:])
