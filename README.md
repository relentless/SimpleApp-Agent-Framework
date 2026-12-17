# SimpleApp Agent Framework

A way to have an AI agent build small personal apps that:

- open from the phone's home screen and work offline
- keep their data on the device, with no server or account
- back themselves up to a folder after every change, which a sync app can send to Google Drive
- carry on working whatever happens to the agent that built them

The first app made this way is [Battery-Tracker](https://github.com/relentless/Battery-Tracker). The working parts of it are collected here as a tested starter app.

## Start a new app

1. Create an empty **public** repo on GitHub with a README. (Free GitHub Pages needs it to be public. Your data is never in it.)
2. Give the agent access to that repo and this one, and say something like:

   > Use the SimpleApp Agent Framework to build me an app that tracks when I water my plants. The repo is Plant-Diary.

3. When it's built, the agent will tell you how to switch on hosting, install it and choose a backup folder.

## What's here

| Path | What it is |
|---|---|
| [`AGENTS.md`](AGENTS.md) | Where an agent starts. `CLAUDE.md` points to it |
| [`docs/process.md`](docs/process.md) | The steps from idea to installed app, and who does each |
| [`docs/architecture.md`](docs/architecture.md) | How the pieces fit together, and the rules that protect data |
| [`docs/style-guide.md`](docs/style-guide.md) | Look, layout, behaviour and wording |
| [`docs/lessons.md`](docs/lessons.md) | Problems already met, and what browsers on Android do and don't allow |
| [`template/`](template) | The starter app. It runs as it is |
| [`tools/`](tools) | Create an app from the template, and draw its icons |
| [`tests/`](tests) | Checks for any app made from the template |

## Keeping it useful

When a new standard is agreed or a problem is solved while building an app, it gets written down here, so the next app starts with it. `AGENTS.md` tells the agent to do this.
