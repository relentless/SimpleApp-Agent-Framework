#!/usr/bin/env python3
"""Check an app made from the template: storage, offline use, updates, backup and restore.

    python3 tests/test_app.py path/to/app

It works on any app built this way, because it drives the shared code directly and reads made-up records from the
app's tests/sample.json. Keep that file in step with the app's data. It does not test the app's own screens.
"""
import functools, http.server, json, pathlib, re, shutil, subprocess, sys, tempfile, threading, time
from playwright.sync_api import sync_playwright

APP = pathlib.Path(sys.argv[1] if len(sys.argv) > 1 else 'template').resolve()
SAMPLE = json.loads((APP / 'tests/sample.json').read_text(encoding='utf-8'))
SLUG = re.search(r"slug: '([^']+)'", (APP / 'config.js').read_text(encoding='utf-8'))[1]
failed = []

def check(what, ok, detail=''):
    print(('  ok    ' if ok else '  FAIL  ') + what + ('' if ok else f'   got: {detail!r}'))
    if not ok: failed.append(what)

def until(page, expression, seconds=8):
    """Wait for something to be true. Playwright's own wait needs eval, which the app's security policy blocks."""
    end = time.time() + seconds
    while not page.evaluate(expression):
        if time.time() > end: raise TimeoutError(expression)
        page.wait_for_timeout(50)

class Server:
    """Serves a copy of the app under a sub-path, as GitHub Pages does. It can be stopped to go offline."""
    def __init__(self, root, port=0):
        class Quiet(http.server.SimpleHTTPRequestHandler):
            def log_message(self, *a): pass
        self.s = http.server.ThreadingHTTPServer(('127.0.0.1', port), functools.partial(Quiet, directory=root))
        self.port = self.s.server_port; threading.Thread(target=self.s.serve_forever, daemon=True).start()
    def stop(self): self.s.shutdown(); self.s.server_close()

# Stands in for Android's folder picker, using the browser's private file area. localStorage.perm plays the permission.
PICKER = """
window.showDirectoryPicker = async () => { if (window.pickError) throw new DOMException('x', window.pickError);
  return (await navigator.storage.getDirectory()).getDirectoryHandle('My backup', { create: true }); };
FileSystemHandle.prototype.queryPermission = async () => localStorage.perm || 'granted';
FileSystemHandle.prototype.requestPermission = async () => { if (localStorage.deny) return 'denied'; localStorage.perm = 'granted'; return 'granted'; };
"""
SAVED = """async () => { try { const d = await (await navigator.storage.getDirectory()).getDirectoryHandle('My backup');
  return JSON.parse(await (await (await d.getFileHandle(APP.slug + '.json')).getFile()).text()); } catch { return null; } }"""

tmp = pathlib.Path(tempfile.mkdtemp()); site = tmp / 'My-App'
shutil.copytree(APP, site, ignore=shutil.ignore_patterns('.git'))
server = Server(str(tmp)); URL = f'http://127.0.0.1:{server.port}/My-App/'
kind = next(iter(SAMPLE)); total = sum(map(len, SAMPLE.values()))

with sync_playwright() as p:
    browser = p.chromium.launch(); errors = []
    def context(picker=True):
        c = browser.new_context(viewport={'width': 360, 'height': 800}, accept_downloads=True)
        c.add_init_script(PICKER if picker else "delete window.showDirectoryPicker; delete Window.prototype.showDirectoryPicker"); return c
    def visit(c, wait=500):
        g = c.new_page(); g.on('pageerror', lambda e: errors.append(str(e)))
        g.on('console', lambda m: errors.append(m.text) if m.type == 'error' and 'ERR_' not in m.text else None)
        g.goto(URL); until(g, 'Data.live'); g.wait_for_timeout(wait); return g
    def shut(g):
        for d in g.locator('dialog[open] [data-close]').all(): d.click()
    backup = json.dumps({'app': SLUG, 'version': 1, 'exported': '2026-02-06T10:00:00Z', **SAMPLE})
    as_file = lambda text: {'name': 'b.json', 'mimeType': 'application/json', 'buffer': text.encode()}

    print('Files')
    cfg = json.loads(browser.new_page().evaluate('src => { const self = {}; new Function("self", src)(self); return JSON.stringify(self.APP); }', (APP / 'config.js').read_text(encoding='utf-8')))
    check('every offline file exists', all((site / f).exists() for f in cfg['files']), [f for f in cfg['files'] if not (site / f).exists()])
    used = re.findall(r'(?:src|href)="([^"#:]+)"', (site / 'index.html').read_text(encoding='utf-8'))
    check('every file the page uses is kept offline', not [u for u in used if u not in cfg['files']], [u for u in used if u not in cfg['files']])
    check('the sample covers every collection', sorted(cfg['collections']) == sorted(SAMPLE), list(SAMPLE))

    print('Version')
    parts = lambda v: tuple(map(int, v.split('.'))) if re.fullmatch(r'(0|[1-9]\d*)(\.(0|[1-9]\d*)){2}', v or '') else None
    check('it is major.minor.patch', parts(cfg.get('version')), cfg.get('version'))
    git = lambda *a: subprocess.run(['git', '-C', str(APP), *a], capture_output=True, text=True, encoding='utf-8')
    live = git('show', 'origin/main:config.js') if (APP / '.git').exists() else None  # only for an app in its own repo
    if live and live.returncode == 0:
        was = re.search(r"version: '([^']+)'", live.stdout); files = [f for f in cfg['files'] if f != './'] + ['index.html', 'sw.js']
        changed = git('diff', '--name-only', 'origin/main', '--', *files).stdout.split()
        check('it has gone up since the last push', not changed or not was or (parts(cfg.get('version')) or ()) > parts(was[1]), f"still {cfg.get('version')}, with changes to {', '.join(changed)}")

    print('Storage and restore')
    c = context(); g = visit(c); check('a new app is empty', g.evaluate('Data.empty'))
    check('the version is on the first screen', g.is_visible('#version') and g.inner_text('#version') == 'v' + cfg.get('version', ''))
    g.click('#openBackup'); g.set_input_files('#bFile', as_file(backup)); until(g, f'Data.count === {total}')
    g.wait_for_timeout(200); first = g.evaluate('Data.dump()')
    check('restore reports what it did', g.inner_text('#bMsg').startswith('Restored'), g.inner_text('#bMsg'))
    check('restoring again adds nothing', g.evaluate('j => Data.missing(JSON.parse(j)).length', backup) == 0)
    g.set_input_files('#bFile', as_file('{"app":"other"}')); g.wait_for_timeout(200)
    check("another app's file is refused", "isn't a" in g.inner_text('#bMsg'), g.inner_text('#bMsg'))
    g.reload(); until(g, 'Data.live'); strip = lambda t: {k: v for k, v in json.loads(t).items() if k != 'exported'}
    check('data survives a reload unchanged', strip(g.evaluate('Data.dump()')) == strip(first))
    h = visit(c); g.evaluate('k => Data.remove(k, Data[k][0].id)', kind); h.wait_for_timeout(300)
    check('other open windows follow', h.evaluate('Data.count') == total - 1, h.evaluate('Data.count')); h.close()
    g.evaluate('j => Data.merge(JSON.parse(j))', backup); check('a deleted record can be restored', g.evaluate('Data.count') == total)
    lists = [(k, r['id'], f) for k, rs in SAMPLE.items() for r in rs for f, v in r.items() if isinstance(v, list) and v and isinstance(v[0], dict) and 'id' in v[0]]
    if lists:
        k, i, f = lists[0]; size = len(g.evaluate('([k, i]) => Data.find(k, i)', [k, i])[f])
        g.evaluate('([k, i, f]) => Data.update(k, i, { [f]: Data.find(k, i)[f].slice(1) })', [k, i, f])
        g.evaluate('j => Data.merge(JSON.parse(j))', backup)
        check('a missing list entry is merged back', len(g.evaluate('([k, i]) => Data.find(k, i)', [k, i])[f]) == size)
    c.close()

    print('An old copy left open in the background')
    c = context(); old = c.new_page(); old.goto(URL + 'README.md')
    old.evaluate("""n => new Promise(r => { const q = indexedDB.open(n); q.onupgradeneeded = () => q.result.createObjectStore('records'); q.onsuccess = () => { window.held = q.result; r(); }; })""", f'{SLUG}-{kind}')
    try: visit(c); ok = True
    except Exception: ok = False
    check("doesn't stop the app loading", ok); c.close()

    print('Automatic backup')
    c = context(); g = visit(c); g.evaluate('j => Data.merge(JSON.parse(j))', backup); g.click('#openBackup')
    g.evaluate("window.pickError = 'AbortError'"); g.click('#aPick'); g.wait_for_timeout(150)
    check('no folder chosen is explained', 'No folder was chosen' in g.inner_text('#aErr'), g.inner_text('#aErr'))
    g.evaluate("window.pickError = ''"); g.click('#aPick'); until(g, "Backup.auto?.at > 0")
    check('choosing a folder saves at once', sum(len(g.evaluate(SAVED)[k]) for k in SAMPLE) == total)
    g.wait_for_timeout(100); check('status is shown', g.inner_text('#iState') == 'On and up to date' and g.inner_text('#iFile') == SLUG + '.json', g.inner_text('#aInfo')); shut(g)
    check('the first screen says when', g.inner_text('#auto').startswith('Backed up today at '), g.inner_text('#auto'))
    g.click('#openAbout'); about = g.inner_text('#aboutDlg')
    check('About says what it is, the version and where backups go', cfg['version'] in about and f'{SLUG}.json in your "My backup" folder' in about and len(g.inner_text('#aboutApp')) > 40, about)
    check('About fits the screen', g.evaluate("document.getElementById('aboutDlg').scrollWidth <= document.getElementById('aboutDlg').clientWidth")); shut(g)
    touch = 'k => Data.update(k, Data[k][0].id, {})'
    drop = 'k => Data.remove(k, Data[k].at(-1).id)'
    g.evaluate(drop, kind); g.wait_for_timeout(900); check('a change is saved by itself', len(g.evaluate(SAVED)[kind]) == len(SAMPLE[kind]) - 1)
    g.evaluate("localStorage.perm = 'prompt'; localStorage.deny = '1'"); g.reload(); until(g, 'Data.live'); g.wait_for_timeout(300)
    check('lapsed permission is quiet until it matters', g.is_hidden('#note'))
    g.evaluate(touch, kind); g.wait_for_timeout(900); check('then a paused backup is flagged', 'paused' in g.inner_text('#note'), g.inner_text('#note'))
    g.evaluate("() => { Backup.patience = 400; window.realAsk = FileSystemHandle.prototype.requestPermission; FileSystemHandle.prototype.requestPermission = () => new Promise(() => {}); }")
    g.click('#note button'); g.wait_for_timeout(1000); check("a permission request that's never answered doesn't hang", not g.evaluate('Backup.busy') and 'paused' in g.inner_text('#note'), g.inner_text('#note'))
    g.evaluate("() => { Backup.patience = 20000; FileSystemHandle.prototype.requestPermission = window.realAsk; }")
    g.evaluate("localStorage.removeItem('deny')"); g.click('#note button'); g.wait_for_timeout(500); check('Allow puts it right', g.is_hidden('#note') and not g.evaluate('Backup.waiting'))
    g.evaluate("navigator.storage.getDirectory().then(d => d.removeEntry('My backup', { recursive: true }))"); g.evaluate(touch, kind); g.wait_for_timeout(900)
    check('a missing folder is flagged', "can't be found" in g.inner_text('#note'), g.inner_text('#note'))
    g.evaluate('j => Data.merge(JSON.parse(j))', backup); g.evaluate('Backup.pick()'); until(g, "Backup.state === 'ok' && !Backup.waiting")
    g.evaluate('(async () => { for (const k of APP.collections) for (const r of [...Data[k]]) await Data.remove(k, r.id); })()'); g.wait_for_timeout(900)
    check('an emptied app never overwrites the backup', sum(len(g.evaluate(SAVED)[k]) for k in SAMPLE) == total)
    g.click('#openBackup'); g.click('#aPick'); g.wait_for_selector('#aAsk:not([hidden])')
    check('a folder with more data offers to restore', 'already has a backup' in g.inner_text('#aQ') and g.is_hidden('#aReplace'))
    g.click('#aMerge'); until(g, f'Data.count === {total}'); check('and restores it', True)
    g.wait_for_timeout(700); g.click('#aOff'); g.wait_for_timeout(200); check('it can be turned off', g.evaluate('Backup.auto === null')); c.close()

    print('Android stalling on the backup folder')
    c = context(); g = visit(c); g.evaluate('j => Data.merge(JSON.parse(j))', backup); g.evaluate('Backup.pick()'); until(g, "Backup.auto?.at > 0 && !Backup.waiting && !Backup.busy")
    c.add_init_script("""const open = IDBFactory.prototype.open; IDBFactory.prototype.open = function (n) {
      if (!n.endsWith('-backup-folder')) return open.call(this, n);
      const r = {}; window.answer = () => { const q = open.call(this, n); q.onsuccess = () => { r.result = q.result; r.onsuccess(); }; }; return r; };""")
    g.reload(); until(g, 'Data.live'); g.evaluate('() => { Backup.silent = true; Backup.draw(); }')
    check('the app still opens with its data', g.evaluate('Data.count') == total)
    check('and says the folder is not responding', 'not responding' in g.inner_text('#auto') and 'No folder' not in g.evaluate("document.getElementById('aMsg').textContent"))
    g.evaluate(touch, kind); g.evaluate('answer()'); until(g, "Backup.auto && !Backup.waiting && !Backup.busy"); check('backup catches up once it answers', g.inner_text('#auto').startswith('Backed up')); c.close()

    print('Manual backup')
    c = context(picker=False); g = visit(c); g.evaluate('j => Data.merge(JSON.parse(j))', backup); g.click('#openBackup')
    check("browsers that can't write to folders are told", "can't write to a folder" in g.inner_text('#aMsg') and g.is_hidden('#aPick'))
    with g.expect_download() as d: g.click('#bJson')
    check('a saved file holds everything', strip(pathlib.Path(d.value.path()).read_text(encoding='utf-8')) == strip(g.evaluate('Data.dump()')))
    if g.is_visible('#bCsv'):
        with g.expect_download() as d: g.click('#bCsv')
        check('CSV downloads', d.value.suggested_filename.endswith('.csv'))
    g.evaluate("""() => { navigator.canShare = () => true; navigator.share = async d => { window.shared = d.files[0].name; }; }"""); shut(g)
    g.click('#openBackup'); g.click('#bShare'); g.wait_for_timeout(150); check('sharing sends a .txt', (g.evaluate('window.shared') or '').endswith('.txt'))
    g.evaluate("() => { navigator.share = async () => { throw new DOMException('x', 'NotAllowedError'); }; }")
    with g.expect_download() as d: g.click('#bShare')
    check('a refused share downloads instead', d.value.suggested_filename.endswith('.json')); shut(g)
    g.evaluate("() => { pref.set('backup', '2020-01-01'); Backup.draw(); }"); check('an old backup brings a reminder', 'days ago' in g.inner_text('#note'))

    print('Screen')
    wide = {w: (g.set_viewport_size({'width': w, 'height': 800}), g.evaluate('document.documentElement.scrollWidth'))[1] for w in (360, 720)}
    check('nothing scrolls sideways', all(v <= k for k, v in wide.items()), wide)
    check('stored text is never run as HTML', g.evaluate("!document.querySelector('main b:empty, main script')") and '<b>' not in g.evaluate("[...document.querySelectorAll('main button')].map(b => b.innerHTML).join('')"))

    print('Updates and offline')
    f = site / 'index.html'; f.write_text(f.read_text(encoding='utf-8').replace('</h1>', ' NEXT</h1>', 1), encoding='utf-8')
    g.close(); g = visit(c, 1200); check('a pushed change shows on the next open', 'NEXT' in g.inner_text('h1'), g.inner_text('h1')); g.close()
    server.stop(); g = visit(c); check('the app opens offline with its data', g.evaluate('Data.count') == total and 'NEXT' in g.inner_text('h1'))
    check('its font is kept offline', g.evaluate("document.fonts.load('16px Nunito').then(f => f.length > 0)"))
    g.evaluate(drop, kind); g.reload(); until(g, 'Data.live'); check('and saves offline', g.evaluate('Data.count') == total - 1)
    check('no errors along the way', not errors, errors[:5]); browser.close()

shutil.rmtree(tmp, ignore_errors=True)
print(f'\n{len(failed)} failed: ' + '; '.join(failed) if failed else '\nAll passed.')
sys.exit(bool(failed))
