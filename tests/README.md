# Tests

```
pip install playwright && playwright install chromium
python3 tests/test_app.py template          # the starter app
python3 tests/test_app.py ../Plant-Diary    # any app made from it
```

They cover storage, restoring, an old copy left open, automatic and manual backup, updates and offline use. They take under a minute and need no network.

They also check that the version is valid, is shown, and has gone up if the app's files differ from `origin/main`. Run `git fetch` first so that compares with the latest push.

They use a stand-in for Android's folder picker, so they can't prove the real one works. They don't test an app's own screens: use those yourself.

Each app needs `tests/sample.json`, holding made-up records for every collection, with at least two records in the first one.
