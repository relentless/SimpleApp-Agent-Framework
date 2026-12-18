# From idea to installed app

## 1. Understand it

Find out, from the request or by asking once:

- What is one record? What gets logged against it over time? What identifies it in real life (a label, a name)?
- What will the owner look at most: one thing to find, a comparison, a trend, what's due?
- What equipment or existing data feeds it, and what does that give? Look it up, and shape the fields around it.
- A name for the app and the repo.

Don't ask about storage, hosting, backup or style. Those are settled here.

## 2. Build it

Follow the steps in `AGENTS.md`. Get adding, viewing and editing records right first. Ideas that depend on having data, such as charts, grouping and colour scales, are better judged once there's some in it.

## 3. Publish it

| Step | Who |
|---|---|
| Create the public repo with a README, and give the agent access | Owner |
| Push the app to `main` | Agent |
| **Settings > Pages > Deploy from a branch > `main`, `/ (root)` > Save** | Owner |
| Wait a minute or two, then open `https://<user>.github.io/<Repo-Name>/` **in Chrome**, with the capitals as in the repo name | Owner |
| Tap **Install**, or **⋮ > Add to Home screen > Install** | Owner |

Most agents can push to a repo but can't create one or change its Pages settings. Check rather than assume.

## 4. Set up backup

1. **Back up > Choose a folder.** Make a new folder inside Documents, named after the app, tap **Use this folder**, then **Allow**. A first copy is saved straight away, and the panel shows the file, folder and time.
2. Install a folder sync app, such as Autosync for Google Drive, and pair that folder with one in Drive. Set it to **Upload only**, so nothing in Drive can alter the phone's copy. Google Drive's own Android app doesn't sync folders.
3. Log something, then check the file in Drive shows the new time.

Several apps can share one synced folder, as each file is named after its app.

## 5. Change it

1. Raise the version (below).
2. Run the tests, and load a backup from the version in use if storage changed.
3. Push to `main`. GitHub takes a minute or two, sometimes up to ten.
4. The owner closes the app fully and opens it again with a connection. Spell this out the first time: swipe up from the bottom of the screen and hold (or tap the square or three-lines button), swipe the app's card up and off the screen, then open it from its icon.
5. The number under the app's name shows whether the update has arrived.

If an update seems stuck, close every copy, including Chrome tabs, and reopen. Restarting the phone does the same.

If a default changes after records were made with the old one, don't change them silently. Offer once, on the first screen, to update them all, with Undo.

### Version numbers (agreed)

Each app has its own [Semver](https://semver.org) number, `major.minor.patch`, in `config.js`. It shows in small text under the app's name. Raise it once per push, and start the commit message with it, such as "1.4.0: Show one habit at a time".

| Part | Raise it when | Example |
|---|---|---|
| Major | An older version couldn't read the new data or backups, or the app works in a different way | 1.4.2 to 2.0.0 |
| Minor | Something is added, or looks or works differently | 1.4.2 to 1.5.0 |
| Patch | Something is fixed, with nothing new | 1.4.2 to 1.4.3 |

A new app starts at 1.0.0. The tests fail if an app's files differ from what's on GitHub and its version hasn't gone up.

This is separate from `version: 1` inside a backup file, which is the backup format and only changes if that does.

## Changing how a screen looks (agreed)

When the owner asks for options, leave the app alone until one is picked. Put three or more on one page at real size, with realistic labels and made-up readings, seen together first and then each full screen with a way to move between them. Include the current design, how many items fit, and your pick.

## Trying an idea before there's a repo

A hosted preview, such as a Claude artifact, is a quick way to settle the screens. Keep its backup format the same as `Data.dump()`, so real data entered there can be restored into the finished app. Once it moves, use only the new one: they don't sync.
