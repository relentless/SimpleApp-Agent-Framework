# Simple App

A small app that keeps its data on your device.

It's a static, installable web app that works offline. It has no server, account, build step or third-party requests. Made with the [SimpleApp Agent Framework](https://github.com/relentless/SimpleApp-Agent-Framework).

| File | Role |
|---|---|
| `index.html`, `style.css`, `app.js` | This app's screens and behaviour |
| `config.js` | Name, version, storage prefix, kinds of record, and files to keep offline |
| `shared/` | Storage, backup and helpers from the framework. Fix problems there first, then copy the folder across |
| `sw.js`, `manifest.webmanifest`, `icons/` | Offline use and installing |

## Data

Records stay in the browser's IndexedDB on the device that entered them. They are never uploaded and aren't in this repo. **Back up** saves them to a folder after every change (Chrome 132+), or by hand in any browser. Clearing the browser's data deletes them, so keep a backup.

## Hosting

**Settings > Pages > Deploy from a branch**, then `main` and `/ (root)`. A pushed change appears the next time the app is opened with a connection.

Run it locally with `python3 -m http.server`, then open `http://localhost:8000`.
