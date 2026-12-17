# Instructions for agents

This repo is for building small, single-user apps that live on the owner's phone. Read this file, then `docs/process.md`. Read the others when you reach that part of the work: `docs/architecture.md` before writing code, `docs/style-guide.md` before designing screens, `docs/lessons.md` before changing anything in `shared/` or diagnosing a problem on the phone.

## Is this the right fit?

Yes, if one person uses the app, mostly on one device, and the data is modest: thousands of records, not millions, and no large photos or video.

Say so before starting if the app needs any of these, because the design here doesn't cover them: live sync between devices, several users, notifications when the app is closed, a secret key, or data that must not sit unencrypted on the phone. `docs/architecture.md` has the options.

## Building an app

```
python3 tools/new_app.py ../Repo-Name --name "Plant diary" --short "Plants" --about "Track when each plant was watered." --colour "#1d5c3a"
```

Then, in the new app:

1. Set `collections` in `config.js`, and describe the data in `App.clean` in `app.js`.
2. Rewrite `app.js`, `index.html` and the end of `style.css`. Redraw `icons/icon.svg` and run `tools/make_icons.py`.
3. Write the About text in `index.html` (`<template id="about">`), and check `made` in `config.js`. Update the text whenever the app changes how it works.
4. Replace `tests/sample.json` with made-up records in the new shape.
5. Run `python3 tests/test_app.py ../Repo-Name`, then use the app's own screens at phone width, in light and dark, and look at screenshots.

Leave `shared/` and `sw.js` alone in the app. If they need fixing, fix them here first, run the tests on `template/`, then copy them across.

**Every push to an app raises `version` in its `config.js`.** The owner reads it on the home screen to tell whether an update has arrived, so say the new number when you hand over. See "Version numbers" in `docs/process.md`.

## Rules that protect the owner's data

1. **Never rename** the `slug`, a collection, or a stored field once the app has real data. Add, and give new fields a default in `clean`.
2. **Never use an IndexedDB version upgrade.** It can lock the owner out of the app. See `docs/lessons.md`.
3. **Never tell the owner to clear browser data or uninstall** to fix a problem. That deletes everything.
4. Every update must open existing data. Before pushing a change to what's stored, load a backup made by the previous version and check it.
5. No silent failure. Every save, backup and folder choice ends in a visible result, with the reason if it failed.
6. Keep real data out of the repos, which are public: no names, records, backups or screenshots of them, in files, tests or commit messages.

## Working with the owner

- Make the app, then improve it in small pushes. Ask only what changes the build; choose sensible defaults for the rest and say what they were.
- Say exactly what was tested and what wasn't. A desktop browser can't prove how Android's folder picker, share menu or install prompt behaves, so ask for a screenshot when those go wrong.
- Give phone steps as short numbered lists with the exact button names.
- UK English, plain words, no jargon in the app or in messages about it. Technical depth is welcome when asked how something works.
- After pushing, say what to do to see the change, with the actual gestures (`docs/process.md`, step 5), and which version number to look for.

## Adding to this framework

When something is agreed or learned that the next app should have, record it here in the same piece of work:

| What | Where |
|---|---|
| A look, layout or wording choice | `docs/style-guide.md` |
| A problem and its cause, or a browser limit | `docs/lessons.md`, with the date |
| A change to how apps are built or released | `docs/process.md` |
| A change to storage, offline or backup | `template/shared/` with a test, and `docs/architecture.md` |

Mark whether the owner **agreed** it or it's a **default** an agent chose. Change a default freely, but ask before changing something agreed. Keep the docs short: replace what's out of date, don't pile up history.
