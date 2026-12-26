# Internet Time Machine

Explore archived designs by domain or public page URL. Try yahoo.com in 2005, open the snapshot, use Back to return to your search, then move the slider to 2015 and compare tabs.

## Run locally

Requires Python 3.9+, curl on PATH, and a modern browser.

    python3 app.py

Open http://127.0.0.1:8766 and stop with Ctrl+C.

## How it works

Vanilla JS waits for slider movement to settle and ignores stale responses. A loopback Python server validates the input and calls the Internet Archive Availability API via curl with a nine-second timeout. It sends the entered URL (including query parameters) to archive.org, so use only public URLs. The default Yahoo search runs on load.

July 1 is the target. The closest capture can fall outside the selected year. The timeline selects dates and does not indicate capture availability. Replay opens in the current tab on web.archive.org. Missing assets, blocked sites, rate limits and archive outages can affect results. The calendar link offers another route if the API fails. Intended for local use only.

## Verify

    python3 -m unittest -v
    node --check main.js

Tests simulate capture selection, unsafe replay hosts, missing data, timeouts and invalid inputs offline. Node is optional for syntax checking.

Successful lookups are cached in sessionStorage for five minutes per tab. The browser preconnects to Wayback. After clicking Open snapshot, the app shows a waiting message and offers a retry after six seconds if navigation is still pending. Once the archive page takes over, its load time depends on Internet Archive and archived assets.
