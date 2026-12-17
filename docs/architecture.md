# Architecture

A static site with no build step, framework, server or third-party requests. GitHub Pages only delivers the files. Everything else happens in the browser.

```
GitHub Pages ──files──▶ service worker (sw.js) ──▶ cached files, used when offline
                              │
                              ▼
   app.js ◀──render── shared/data.js ◀────▶ shared/store.js ◀────▶ IndexedDB, one database per collection
 (this app)  ──put/update──▶  │
                              └─ on change ─▶ shared/backup.js ──▶ <slug>.json in a chosen folder ──▶ sync app ──▶ Google Drive
```

## Files in an app

| File | Role | Edit per app? |
|---|---|---|
| `config.js` | Name, `version`, `slug`, `collections`, files to keep offline | Once, then `version` on every push |
| `index.html`, `app.js`, end of `style.css` | Screens and behaviour | Yes |
| `tests/sample.json` | Made-up records for the tests | Yes |
| `shared/ui.js` | Escaping, dates, preferences, banner, toast with undo, `act()` for save buttons | No |
| `shared/store.js` | IndexedDB: committed writes, and updates to other open windows | No |
| `shared/data.js` | Records in memory, backup format, merging | No |
| `shared/about.js` | About page: the parts that are the same for every app | No |
| `shared/backup.js` | Back up sheet, automatic backup, restore, reminders, install, start-up | No |
| `sw.js` | Offline use and updates | No |

Scripts are plain and share one scope, loaded in the order shown in `index.html`. `backup.js` is last because it starts the app.

## What the app provides

```js
const App = {
  clean: { items: raw => ({ name: String(raw.name ?? ''), entries: [...] }) },  // one per collection
  render() { ... },                                                              // draw from Data
  csv: () => [['Name', 'Date'], ...],                                            // optional
};
```

- **`clean`** receives every record from storage and from backup files, however old or damaged, and returns a complete one. This is how the data changes shape over time: there are no migrations.
- **`render`** runs after every change, including from another window. Forms live in fixed HTML outside what it redraws, so it never wipes something being typed.

## What the app uses

```js
Data.items                                   // [{ id, ...fields }]
await Data.put('items', { name: 'Fern' })    // returns the id
await Data.update('items', id, { name })     // changes only those fields
await Data.remove('items', id)
Data.find('items', id)

act(button, errorElement, async () => { if (!name) return 'Give it a name.'; await Data.put(...) })
toast('Fern deleted', () => Data.put('items', old))   // with Undo
pref.get('sort'); pref.set('sort', 'name+')           // preferences only, never records
```

Put things logged over time inside their record, as a list of objects that each have an `id`. Restoring then merges them one by one. Use a separate collection only for things that stand alone.

## Storage rules

- Names are `<slug>-<collection>`. All apps on one `github.io` address share storage, so the prefix is what keeps them apart.
- Databases are opened without a version and never upgraded. New kind of data: new collection. New field: default in `clean`.
- A save is reported only once the browser has committed it.
- `localStorage` holds preferences and backup dates, nothing that matters.

## Backup rules

- The file is `{ app, version, exported, <collection>: [records] }`, readable JSON named after the slug.
- It's rewritten shortly after every change, then read back and compared.
- The app's own data loads first. Nothing about the backup folder is waited for at start-up.
- It's one-way: the app never reads the folder by itself. This is **backup, not sync**.
- An app with no data never writes, so a fresh install can't wipe a good backup.
- If a chosen folder holds data the app lacks, it offers to restore first.
- Restoring adds what's missing. It doesn't remove or overwrite anything.
- The file is replaced each time, so a mistaken delete reaches it too. Undo covers the moment. For longer, rely on the version history of wherever it's synced, or save a copy by hand now and then.
- Reminders: with a folder, only when a change hasn't been saved. Without one, when there are changes and the last backup is 30 days old, or after 7 days if there's never been one.

## Offline and updates

The service worker tries the network first and falls back to its cached copy after 2.5 seconds or with no connection. A push therefore shows on the next open. The version number is there for people to read, and caching doesn't depend on it. Any new file must be added to `files` in `config.js`, or it won't work offline. The tests check this.

## Security

- The page's content security policy allows no outside requests and no inline scripts. Keep it. Bundle fonts and libraries in the repo.
- Everything stored or typed goes through `esc()` or `textContent` before it reaches the page.
- The repo is public and so is the app's address. Never put keys, personal details or real records in it.
- Data on the phone isn't encrypted by the app, and other pages on the same `github.io` address could read it. Don't use this for passwords, or medical or financial records.

## When this isn't enough

| Need | Option | Cost |
|---|---|---|
| Use on several devices | Each device writes to its own folder, merging through **Restore** by hand | Clumsy, but nothing to build |
| Real sync | Write to the Google Drive, Dropbox or OneDrive service directly | Registering an app, sign-in, and deciding what happens when two devices change the same thing |
| No browser involved, or lasting folder access | Wrap the same files as an Android app, such as with Capacitor | Building, signing, and installing each update by hand |
| Several users, or notifications | A hosted database and accounts | A different kind of project |

## Battery-Tracker

It came before this template and keeps its logic in a single `index.html`, with its own storage names. Copying `shared/` into it would make its data seem to vanish. Moving it over would need the old databases read and restored into the new ones first.
