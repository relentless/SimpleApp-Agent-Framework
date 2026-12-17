/* The app itself. This is the file to rewrite; the shared folder stays as it is.
   App must provide:
     clean   one function per collection in config.js, turning a stored or restored record into a complete, safe one
     render  draws the screen from Data; called after every change, so it must not touch a form being typed in
     csv     optional: rows for the spreadsheet export, header first */
'use strict';
const App = {
  clean: {
    /* Old records and backup files pass through here, so give every field a default and never drop one you still need. */
    items: r => ({
      name: String(r.name ?? ''),
      notes: String(r.notes ?? ''),
      entries: (Array.isArray(r.entries) ? r.entries : [])
        .filter(e => e && isDate(e.d) && Number.isFinite(+e.value))
        .map(e => ({ id: String(e.id || uid()), d: e.d, t: +e.t || 0, value: +e.value }))
        .sort((a, b) => a.d < b.d ? -1 : a.d > b.d ? 1 : a.t - b.t),
    }),
  },

  render() {
    const n = Data.items.length, words = $('find').value.trim().toLowerCase().split(/\s+/).filter(Boolean);
    const [key, dir] = [sort.slice(0, -1), sort.endsWith('-') ? -1 : 1];
    $('sum').textContent = n ? plural(n, 'item') + '.' : 'Nothing here yet.';
    $('empty').hidden = !!n; $('tools').hidden = !n;

    const latest = r => r.entries.at(-1);
    const rows = Data.items.filter(r => words.every(w => (r.name + ' ' + r.notes).toLowerCase().includes(w))).sort((a, b) => {
      if (key === 'name') return byText(a.name, b.name) * dir;
      const x = latest(a)?.[key], y = latest(b)?.[key];
      if (x == null || y == null) return (x == null) - (y == null) || byText(a.name, b.name); // blanks last, either way
      return (x < y ? -1 : x > y ? 1 : 0) * dir || byText(a.name, b.name);
    });
    const th = (id, text, c = '') => `<th scope="col" class="${c}"${key === id ? ` aria-sort="${dir > 0 ? 'ascending' : 'descending'}"` : ''}><button data-sort="${id}">${text}${key === id ? (dir > 0 ? ' ↑' : ' ↓') : ''}</button></th>`;
    $('list').innerHTML = rows.length ? `<table class="list"><thead><tr>${th('name', 'Name')}${th('d', 'Last logged')}${th('value', 'Value', 'n')}</tr></thead><tbody>${rows.map(r => {
      const e = latest(r);
      return `<tr data-id="${esc(r.id)}"><td><button>${esc(r.name)}</button></td><td>${e ? fmtDate(e.d) : '–'}</td><td class="n">${e ? e.value.toLocaleString('en-GB') : '<small>None</small>'}</td></tr>`;
    }).join('')}</tbody></table>` : n ? '<p class="in">Nothing matches that.</p>' : '';

    if (current) drawItem();
  },

  csv: () => [['Name', 'Notes', 'Date', 'Value'], ...Data.items.flatMap(r => (r.entries.length ? r.entries : [{}]).map(e => [r.name, r.notes, e.d, e.value]))],
};

let sort = /^(name|d|value)[+-]$/.test(pref.get('sort')) ? pref.get('sort') : 'name+', current = null;

$('find').oninput = () => App.render();
$('list').onclick = e => {
  const s = e.target.closest('[data-sort]')?.dataset.sort;
  if (s) { sort = s + (sort === s + '+' ? '-' : '+'); pref.set('sort', sort); App.render(); $('list').querySelector(`[data-sort="${s}"]`)?.focus(); return; }
  const id = e.target.closest('tr[data-id]')?.dataset.id; if (id) openItem(id);
};

/* Add: the sheet stays open, ready for the next one */
$('openAdd').onclick = () => { $('addF').reset(); $('addErr').textContent = ''; $('addOk').hidden = true; $('addDlg').showModal(); $('addName').focus(); };
$('addF').onsubmit = e => { e.preventDefault(); act($('addGo'), $('addErr'), async () => {
  const name = $('addName').value.trim();
  if (!name) return 'Give it a name.';
  if (Data.items.some(r => r.name === name)) return name + ' already exists.';
  await Data.put('items', { name, notes: '', entries: [] });
  $('addF').reset(); $('addOk').textContent = name + ' added. Enter the next one, or close.'; $('addOk').hidden = false; $('addName').focus();
}); };

/* One item */
let dateTouched = false;
$('logDate').oninput = () => dateTouched = true;
function resetLog() { $('logF').reset(); $('logDate').value = $('logDate').max = today(); dateTouched = false; $('logErr').textContent = ''; }
function openItem(id) {
  current = id; const r = Data.find('items', id);
  resetLog(); $('editErr').textContent = ''; $('editName').value = r.name; $('editNotes').value = r.notes;
  drawItem(); $('itemDlg').showModal(); $('itemDlg').scrollTop = 0;
}
$('itemDlg').addEventListener('close', () => current = null);
function drawItem() {
  const r = Data.find('items', current);
  if (!r) { $('itemDlg').close(); return; }
  $('itemH').textContent = r.name;
  $('history').innerHTML = r.entries.length ? [...r.entries].reverse().map(x =>
    `<div class="row" data-id="${esc(x.id)}"><span><b>${x.value.toLocaleString('en-GB')}</b><small>${fmtDate(x.d)}</small></span><span></span><button class="del" aria-label="Delete entry from ${fmtDate(x.d)}">Delete</button></div>`).join('') : '<p class="hint">Nothing logged yet.</p>';
}
$('logF').onsubmit = e => { e.preventDefault(); act($('logGo'), $('logErr'), async () => {
  const d = dateTouched ? $('logDate').value : today(), v = $('logValue').value; // stamped when saved, as the app may sit open overnight
  if (v === '') return 'Enter a number.';
  if (!isDate(d) || d > today()) return 'Enter a date that isn\'t in the future.';
  await Data.update('items', current, { entries: [...Data.find('items', current).entries, { id: uid(), d, t: Date.now(), value: +v }] });
  const { name } = Data.find('items', current);
  resetLog(); $('itemDlg').close(); toast(name + ' saved'); // logging is usually the whole visit, so go back to the first screen
}); };
$('history').onclick = e => {
  if (!e.target.closest('button')) return;
  const item = current, x = Data.find('items', item).entries.find(y => y.id === e.target.closest('.row').dataset.id);
  act(e.target, $('logErr'), async () => {
    await Data.update('items', item, { entries: Data.find('items', item).entries.filter(y => y.id !== x.id) });
    toast('Entry deleted', () => Data.update('items', item, { entries: [...Data.find('items', item).entries, x] }));
  });
};
$('editF').onsubmit = e => { e.preventDefault(); act($('editGo'), $('editErr'), async () => {
  const name = $('editName').value.trim();
  if (!name) return 'Give it a name.';
  if (Data.items.some(r => r.id !== current && r.name === name)) return name + ' already exists.';
  await Data.update('items', current, { name, notes: $('editNotes').value.trim() }); toast('Details saved');
}); };
$('del').onclick = () => act($('del'), $('editErr'), async () => {
  const r = Data.find('items', current);
  await Data.remove('items', r.id); if ($('itemDlg').open) $('itemDlg').close();
  toast(r.name + ' deleted', () => Data.put('items', r));
});
