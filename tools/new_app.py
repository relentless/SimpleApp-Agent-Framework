#!/usr/bin/env python3
"""Start a new app from the template.

    python3 tools/new_app.py ../Plant-Diary --name "Plant diary" --short "Plants" \\
        --about "Track when each plant was watered." --colour "#1d5c3a"

The folder may be a freshly cloned repo: .git is left alone and an existing README is replaced.
The About page gets this month, and the owner and address of the folder's GitHub repo if it has one.
It stops if the folder already holds an app. --slug defaults to the name, e.g. plant-diary.
"""
import argparse, datetime, json, pathlib, re, shutil, subprocess, sys

TEMPLATE = pathlib.Path(__file__).resolve().parent.parent / 'template'


def rgb(h): return [int(h[i:i + 2], 16) for i in (1, 3, 5)]
def darker(h, keep): return '#' + ''.join(f'{round(c * keep):02x}' for c in rgb(h))
def paler(h, mix): return '#' + ''.join(f'{round(c + (255 - c) * mix):02x}' for c in rgb(h))


def contrast_with_white(h):
    lin = [c / 12.92 if c <= .03928 else ((c + .055) / 1.055) ** 2.4 for c in (v / 255 for v in rgb(h))]
    return 1.05 / (.2126 * lin[0] + .7152 * lin[1] + .0722 * lin[2] + .05)


def main():
    a = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    a.add_argument('folder'); a.add_argument('--name', required=True); a.add_argument('--short')
    a.add_argument('--about', required=True); a.add_argument('--colour', default='#0b3f97'); a.add_argument('--slug')
    o = a.parse_args()
    out = pathlib.Path(o.folder)
    slug = o.slug or re.sub(r'[^a-z0-9]+', '-', o.name.lower()).strip('-')
    short = o.short or o.name
    if not re.fullmatch(r'[a-z0-9]+(-[a-z0-9]+)*', slug): sys.exit('The slug needs lower-case letters, numbers and single hyphens.')
    if not re.fullmatch(r'#[0-9a-fA-F]{6}', o.colour): sys.exit('Give the colour as six digits, such as "#0b3f97".')
    if contrast_with_white(o.colour) < 7: sys.exit(f'{o.colour} is too light for white text (contrast {contrast_with_white(o.colour):.1f}, needs 7). Pick a deeper shade.')
    if any(c in o.name + o.about + short for c in '<>&"\\\n\'`'): sys.exit('Leave quotes, backslashes and < > & out of the name and description.')
    if len(short) > 12: print(f'Note: "{short}" may be cut off under the icon. --short can give a name of 12 letters or fewer.')
    if (out / 'index.html').exists() or (out / 'config.js').exists(): sys.exit(f'{out} already holds an app.')

    shutil.copytree(TEMPLATE, out, dirs_exist_ok=True)

    def edit(name, *pairs):
        f = out / name; s = f.read_text(encoding='utf-8')
        for old, new in pairs:
            if old not in s: sys.exit(f'Template problem: {old!r} not found in {name}')
            s = s.replace(old, new)
        f.write_text(s, encoding='utf-8')

    about, dark = 'A small app that keeps its data on your device.', darker(o.colour, .4)
    remote = subprocess.run(['git', '-C', str(out), 'remote', 'get-url', 'origin'], capture_output=True, text=True).stdout if (out / '.git').exists() else ''
    repo = re.search(r'github\.com[:/]([\w.-]+)/([\w.-]+?)(?:\.git)?/?\s*$', remote)
    made = f"when: '{datetime.date.today():%B %Y}', by: '{repo[1] + ', with Claude' if repo else ''}', code: '{f'https://github.com/{repo[1]}/{repo[2]}' if repo else ''}'"
    edit('config.js', ("when: '', by: '', code: ''", made), ("name: 'Simple App'", f"name: '{o.name}'"), ("slug: 'simple-app'", f"slug: '{slug}'"))
    edit('index.html', ('Simple App', o.name), (about, o.about), ('#0b3f97', o.colour), ('#07183a', dark))
    edit('README.md', ('# Simple App\n', f'# {o.name}\n'), (about, o.about))
    edit('style.css', ('light-dark(#0b3f97, #07183a)', f'light-dark({o.colour}, {dark})'),
         ('light-dark(#072f75, #040f26)', f'light-dark({darker(o.colour, .74)}, {darker(o.colour, .25)})'), ('--soft: #c9dcff', f'--soft: {paler(o.colour, .8)}'))
    m = out / 'manifest.webmanifest'; j = json.loads(m.read_text(encoding='utf-8'))
    j.update(name=o.name, short_name=short, description=o.about, background_color=o.colour, theme_color=o.colour)
    m.write_text(json.dumps(j, indent=2, ensure_ascii=False) + '\n', encoding='utf-8')
    try:
        from make_icons import make
        make(out, o.colour)
    except Exception as e:
        print(f'Icons not redrawn ({type(e).__name__}). Run tools/make_icons.py once Playwright is installed.')
    print(f'Created {out} ({o.name}, stored as "{slug}"). Next: write app.js and index.html, then run tests/test_app.py {out}')


if __name__ == '__main__':
    main()
