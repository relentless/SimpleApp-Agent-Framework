# Lessons

Each of these cost time once. Browser facts were checked in December 2026 and may have changed: check again if one matters.

## Storage

**The app stuck on "Loading…" after an update.** The update raised the IndexedDB version. The browser won't upgrade while another copy of the app is open, and a copy frozen in a background Chrome tab never lets go. No error, just waiting. Closing all copies brought the data back. *So:* never upgrade a database; open without a version, and put new kinds of data in a new one. The app also shows a message if loading takes over 6 seconds.

**Data is tied to one browser on one device.** The same address in another browser shows an empty app. *So:* settle which browser before real data goes in.

**All apps on one `github.io` address share storage**, and clearing that site's data clears them all. *So:* prefix every name with the slug, and clean up only your own caches.

**Browsers may clear data when space is low**, unless they agree to protect it. Chrome tends to agree once the app is installed. *So:* ask with `navigator.storage.persist()` and show the answer.

## Browsers on Android

| | Chrome | DuckDuckGo |
|---|---|---|
| Install as an app | Yes | Shortcut only, as far as we know |
| Write to a chosen folder | Yes, from version 132 | No sign of support |
| Data safety | Stays until cleared | The Fire Button can wipe it. Marking the site Fireproof helps, but reports differ on whether everything survives |

*So:* use Chrome for these apps, whatever the everyday browser is. Ask which browser is in use before giving steps.

**The app can't see a folder's full path**, only its name. This is deliberate in the browser and can't be changed. *So:* suggest a distinctive folder name.

**Folder access can lapse after a restart.** Chrome may ask again, and can only be asked just after a tap. *So:* ask once per visit when something is saved, then fall back to a banner with an **Allow** button.

**Android may refuse top-level folders** such as Downloads. *So:* suggest a new folder inside Documents.

**Choosing a folder could end with no feedback.** Cancelling and some failures look the same to the app, and Android may restart the app while the picker is open. *So:* show each step, explain an empty result, and notice on reopening if a choice was interrupted.

**Chrome's share menu may refuse `.json` files.** *So:* share the same content as `.txt`, accept either when restoring, and download instead if sharing fails.

**Google Drive's Android app doesn't sync folders.** *So:* use a sync app on the backup folder, set to upload only.

**"Backing up…" could stay on screen for good.** Chrome's request for folder access may never be answered, and that wait had no limit (17 Dec 2026). *So:* put a limit on every storage and permission call, then show the **Allow** banner.

**A blank app that said no folder was chosen.** It read the remembered folder before its own data, and Android stalled on the folder, so nothing loaded and no message showed (17 Dec 2026). The data was fine. *So:* load the app's data first, treat the folder as something that may never answer, and don't say "none chosen" until that's known. Keep anything that changes often out of the record holding the folder.

## Updates

**A pushed change didn't appear.** The first version showed the cached copy and updated behind it, so changes took two openings and sometimes looked missing. *So:* try the network first, with a short limit. Still allow a few minutes for GitHub Pages.

**"Pause app" on Android isn't "close".** It greys out the icon until midnight. *So:* say "swipe it away from your recent apps".

**"Close the app fully" wasn't clear.** The owner hadn't met swiping an app away from recent apps. *So:* give the gestures, and the version number to look for afterwards.

## Building

**Slow on the phone, quick on the desktop.** A desktop test can't show how a phone's graphics chip or storage behaves. *So:* tapping the version number shows how long the last save, redraw and backup took. Ask for that first. Draw with plain shapes: a dotted line made of zero-length dashes was the suspect in one slowdown, not proven, and was swapped for circles.

**Quick taps can go missing if a tap redraws its own button.** The button is replaced while the next tap is halfway through. *So:* where things are logged by tapping repeatedly, update the buttons in place and queue the saves. `app.js` in Habitual does this.

**Dictated names can be wrong.** A product name that finds nothing may be a similar-sounding one. *So:* check the likely match, build with it, and say what you assumed.

**Ask what the equipment reports.** Knowing the model of the charger changed which fields were worth having, and which of its readings to trust.

**Test with a copy of the real data** before handing over a move to a new version, then compare every record. Use a local copy only. Never commit it.

**A test tool can be blocked by the app's own security policy.** Playwright's `wait_for_function` needs eval. *So:* poll with `evaluate`, as `tests/test_app.py` does.
