# Changelog

All notable changes to MVidarr will be documented in this file.

The format is based on [Keep a Changelog](https://keepachangelog.com/en/1.0.0/),
and this project adheres to [Semantic Versioning](https://semver.org/spec/v2.0.0.html).

## [Unreleased]

### Security
- Pillow CVE-2026-137940 (GHSA-rr9w-vmjp-9cg9, ImageMath `INT32_MIN / -1` crash; Dependabot #129/#130, code scan #149): no patched release exists (13.0.0 is latest). MVidarr never calls `ImageMath`, so it is not reachable; the CI audit ignores this one ID until Pillow ships a fix (remove `--ignore-vuln` in `unified-security.yml` then)
- docutils 0.22.4 CVE-2026-144963/144966 (dev-only, via sphinx): not fixable, 0.23.1 conflicts with sphinx 9.1.0 / sphinx-rtd-theme 3.1.0 (`docutils<0.23`) and sphinx 9.2 needs Python 3.13. Not in the Docker image
- urllib3 2.8.0 → 2.8.1 (fixes proxy-header disclosure through tunnels, multi-member gzip memory exhaustion, negative chunk-size DoS; all High per upstream notes)

### Fixed
- `Unified Security Audit`: the Semgrep step is skipped when an earlier gating step fails, so no SARIF was produced and GitHub reported a code scanning "configuration error". It now runs unless cancelled

### Changed
- Weekly Dependabot sweep (supersedes #700-#704): httpx 0.29.0 (drops Python 3.9 only), pydantic 2.14.4, pyotp 2.12.5, starlette >=1.11.2 (route-matching backtracking fix)

## [1.2.3] - 2026-12-20

Maintenance release: weekly dependency sweep (PR #698, supersedes #692-#697). No CVEs; pip-audit clean.

### Changed
- aiohttp 3.14.4 → 3.14.5 (WebSocket control-frame bug fix), redis 8.2.0 → 8.2.1, marshmallow 4.3.1 → 4.4.0
- Dev/CI: pytest 9.2.0, imagehash 5.0.3 (only used by a disabled visual test), ruby/setup-ruby 1.349.0

## [1.2.2] - 2026-12-13

Maintenance release: MusicBrainz TLS verification re-enabled, repaired security-audit workflow, weekly dependency sweep.

### Security
- MusicBrainz API requests verified TLS certificates as disabled (`verify=False`, flagged by Semgrep `disabled-cert-validation`) because of an old certificate problem. musicbrainz.org's certificate validates fine now, so verification is back on and the `urllib3.disable_warnings` call is gone. Covered by `tests/unit/test_musicbrainz_tls_verification.py`.

### Changed
- Dependencies: pydantic-settings 2.15.0 -> 2.16.4 (secrets-source hardening), bcrypt 5.1.0, packaging 26.4, ruby/setup-ruby 1.348.0 (supersedes #683, #685, #686, #687).
- Removed the unused `passlib` dependency (nothing in `src/` imports it); closes #682 instead of bumping it.
- Not taken: SQLAlchemy 2.1.10 (#684). CI fails on 3.11 and 3.12 (`greenlet` no longer installed by default), 2.1 changes ORM update/delete session-sync semantics, and 2.0.x still gets fixes. Dependabot is told to ignore the 2.1 minor version; revisit with v2.0.
- #650 (users created with a password cannot log in) is deferred to v2.0.

### Fixed
- `Unified Security Audit` failed at "Install Secret Detection Tools" (2026-12-13): the unauthenticated GitHub API call that resolves the latest GitLeaks version came back empty, producing a 404 on `gitleaks__linux_x64.tar.gz`. It now uses an authenticated `gh api` call and fails with a clear message if the version cannot be resolved.

### Triage
- The 11 other open Semgrep alerts are false positives and are dismissed in GitHub: `avoid-sqlalchemy-text` on static SQL, hardcoded table lists, `information_schema` table names and validated identifiers; `use-defused-xml` on `export_formatters.py`, which only generates XML (XML import already uses `defusedxml`); `unvalidated-password` on `set_password`/`AuthService`, which validate strength before hashing.

## [1.2.1] - 2026-12-07

Security and maintenance release: lxml security fixes, a dependency sweep, and a repaired security-audit workflow.

### Security
- lxml 6.1.3 -> 6.2.1: fixes GHSA-23p9-v872-36p9 (`CDATA()` content ending in `]` could leak heap data into `xmlfile` output) and GHSA-59qx-3jjv-x996 (`iterparse()`/`XMLPullParser` crash on non-wellformed entities). pip-audit did not flag either yet.

### Changed
- Dependencies: uvicorn 0.55.0, python-multipart 0.0.34, redis 8.2.0, opencv-python-headless >=5.1.0.95, ruby/setup-ruby 1.346.0 (supersedes #671-#676).

### Fixed
- `Unified Security Audit`: the pip-audit, Safety, TruffleHog3 and Semgrep steps were silently doing nothing (invalid flags `--requirement`/`--max-depth`, deprecated semgrep-action, no SARIF file). Fixed the flags, run Semgrep from pip, and let a pip-audit finding fail the job.
- The scheduled `Unified Security Audit` workflow failed every run since 2026-12-01 at "Install Trivy" (deprecated `apt-key` and the old apt repo). It now uses `aquasecurity/setup-trivy`, pinned to a commit SHA.
- `scripts/fix_musicbrainz_years.py` no longer counts MusicBrainz timeouts and connection errors as "no confident match". Failed lookups are listed and counted separately, and the summary says when the run is incomplete.

## [1.2.0] - 2026-11-30

Bug-fix release for the v1.2 milestone (#646-#649, #651, #653) plus a dependency sweep.

### Changed
- **The "Require User Authentication" setting is removed (#648).** It never worked: only the page templates honoured it, so choosing *Disabled* rendered every page as admin while every `/api` call still returned 401 and bounced back to login. Authentication is always required now, and a stale stored `require_authentication=false` is ignored. If you want no login on a trusted LAN, put an authenticating reverse proxy in front instead.

### Fixed
- **Video thumbnail click played and navigated at once (#653).** The thumbnail wrapped a link to the artist page, so one click started playback and left the page, aborting it ("Error loading video for playback"). The thumbnail now only plays; the artist link remains in the card text. The play button was hover-only and invisible on phones; it is now always shown on touch devices.
- **Phone navigation (#651, thanks @neononyx, PR #652).** A menu button opens the sidebar at 768px and below, and the search bar no longer covers the user/logout buttons.
- **Wrong years from MusicBrainz (#646).** The lookup took the single top search hit, often a later compilation, live or remastered recording. It now compares up to 15 candidates, ignores live/remaster/remix/etc. variants and title/artist mismatches, uses the earliest remaining date, and leaves the year empty when nothing matches confidently. An existing year is never overwritten. **Optional repair:** `scripts/fix_musicbrainz_years.py` re-checks existing years and only ever lowers them (dry run by default, back up first).
- **Artist thumbnail search (#647).** Result previews were cropped to a thin strip and **Use This** only previewed the image. Previews now show the whole image with its dimensions (click for full size), and Use This applies it and confirms with "Thumbnail updated".
- **Create User / User Details pages returned a 500 (#649).** They redirect to `/admin` until multi-user support lands (v2.0, #650).

### Dependencies
- fastapi 0.165.0, pytest-asyncio 1.5.0 and flake8 7.5.0 (dev), ruby/setup-ruby 1.343.0. celery 5.7.0 is not taken: it hard-pins `python-dateutil==2.9.0.post0`, which conflicts with the python-dateutil 4.0.0 pin.
- pip-audit is clean on all three requirements files; no open Dependabot or code-scanning alerts.

## [1.1.9] - 2026-11-24

Bug-fix and hardening release: 10 issues reported against 1.1.8 (#628-#636 and #640, thanks @neononyx) plus two follow-ups from the 1.1.8 work (#622, #623). Several of these corrupted or misplaced data, and the frontend hardening is a security fix; read **Maintenance** before upgrading a large library.

### Security
- **Stored XSS via video/artist text (#622).** Titles, artist names and descriptions come from YouTube, yt-dlp, MusicBrainz and the filesystem, and reached `innerHTML` and HTML attributes unescaped (an uploader could put `"` in a title and inject `onerror=` into an authenticated session). Every pre-existing `escapeHtml` used the `textContent`/`innerHTML` trick, which does **not** escape `"` or `'`, so even the "correct" uses were breakable in attributes. One shared, quote-safe helper (`frontend/static/js/html-escape.js`, loaded first by `base.html`, the wizard and the admin page) replaces all local copies; ~160 interpolations and ~40 inline-handler arguments were converted (the old `escapeHtmlAttr` approach cannot protect a quoted JS string inside an attribute, because the browser decodes the attribute before the JS runs: such values are now passed with `escapeJsArg`). Toasts and confirm dialogs are sanitized centrally, `highlightSearchTerms` always escapes, and a CI ratchet test fails on a new unescaped sink.

### Fixed
- **Metadata enrichment overwrote YouTube IDs (#634).** Force refresh could replace a downloaded video's `youtube_id` with a fuzzy title match, so the record no longer matched its file (and a playlist sync then re-added and re-downloaded it). Enrichment now only *fills* an empty ID and skips an ID another video already owns instead of failing with an `IntegrityError`.
- **Playlist sync died on videos with more than 2.1 billion views (#630).** `view_count`/`like_count` are now BIGINT (migration 026, idempotent) and each playlist video is saved in its own savepoint, so one rejected row no longer discards the whole sync.
- **Scheduler settings did nothing (#631).** The Settings page edited beat's schedule in the web process's memory while beat, a separate program, kept a hard-coded one (downloads every 2h, discovery and playlist sync every 6h). Beat now fires one `scheduler-tick` every 5 minutes and each job runs only when its **saved** schedule says it is due (hourly, every N hours/minutes, daily, twice daily, weekly, named days, at HH:MM **UTC**), so a change applies within about 5 minutes with no restart. A slot missed while the container was down runs once at the next tick; the last run is claimed in the database so two worker processes can never run a job twice. The Playlist Sync Interval setting, which was never read, now works. **Root cause also fixed:** `SettingsService`'s cache was per process and never refreshed, so the Celery worker never saw a setting changed in the web UI until restarted (this also affected the #604 quality cap for scheduled downloads); it now refreshes every 30 seconds and keeps the last known settings if a refresh fails.
- **Imports downloaded into the uploading channel's folder (#629).** `Smack My Bitch Up` ended up under `The Prodigy - Topic/`; downloads now go to the artist's folder like every other path.
- **Playlist "Auto-download new videos" posted to a MeTube that is not in the stack (#632).** It now uses MVidarr's own downloader, after the sync commits, at the monitor's quality, regardless of the artist's own download setting, and reverts the video to WANTED if dispatch fails. Playlist videos now also get a `url` (it was NULL).
- **Downloads often ended up as MKV (#633).** Every download is now merged into MP4, which holds every codec combination YouTube serves, so H.264+Opus and VP9+AAC no longer produce MKV (and the transcoding notice).
- **Bulk edit always failed (#636).** The page read controls that do not exist and sent a request shape the API ignored. Artist (found or created once for all selected videos) and year now work, and HTTP errors or "0 videos updated" are reported instead of success.
- **The Edit Video form silently dropped fields (#635).** Year, Album, Duration, Description and Video URL are saved. A YouTube Video URL re-derives `youtube_id`/`youtube_url` (the UI's way to fix a wrong ID); an ID owned by another video is a 409. **"Move file to artist folder if needed" now works**: the media file and its sidecars (`.info.json`, subtitles) move into the new artist's folder, nothing is ever overwritten, it is all-or-nothing, files are restored if the database commit fails, and a name conflict is a 409 that saves nothing. The form also showed "updated successfully" for failed saves; it now shows the server's error.
- **MvTV filters (#628).** The genre list reads the genres the API actually returns, the artist filter sends an artist ID, filtered loads use the API's 500 cap (1000 was a 422 shown as "No videos found"), failed requests are errors, and `/api/videos/search` gains a minimum-quality filter (`quality=720p` means 720p and above).
- **A wrong Last.fm match could not be corrected (#640).** The artist page now has editable *Last.fm Name* and *MusicBrainz ID* fields (blank clears the match; the MusicBrainz ID must be a UUID and the Last.fm name may not contain `<`, `>` or control characters). Renaming an artist (beyond case/spacing) now resets its Last.fm match so the next Auto-match uses the new name, because enrichment looks Last.fm up by the stored name first and, since 1.1.8, so do per-track lookups. Not done on purpose: auto-rejecting "suspicious" matches (a heuristic would silently block legitimate ones) and clearing a Wikipedia link derived from the old name (it may be user-entered).
- **Thumbnail route starved the database pool (UI freeze).** `/api/videos/<id>/thumbnail` held a pooled connection while awaiting downloads and streaming files, so a page requesting ~200 thumbnails at once exhausted the 30-connection pool and every other request (including the wizard-status check) timed out for up to 90 seconds. It now releases the connection before doing slow work. Exposed by the per-request sessions of 1.1.8, which had been hiding it behind one shared session.
- **`reset_password.py` is no longer stricter than login (#623):** it accepts any password the login box accepts (8+ characters, at most 72 bytes).

### Maintenance
All of these are **dry runs by default**; add `--apply` to change anything, and back up your database first. Run each on a copy of your library if you can. Details in `scripts/README.md`.
- `scripts/fix_youtube_ids.py` restores YouTube IDs from each file's `.info.json` (#634). A video whose file's ID is already used by another row is reported as a probable duplicate and left alone: it needs a human decision. `--fill-missing` also fills videos that never had an ID.
- `scripts/fix_misfiled_videos.py` moves downloads that landed in a channel-named folder into their artist's folder (#629).
- `scripts/remux_mkv_to_mp4.py` losslessly converts existing MKV downloads with `ffmpeg -c copy` (#633): written to `.mp4.part`, verified, database updated, and only then is the MKV deleted (`--keep-original` to retain it).
- Migration 026 runs automatically on startup (widens two columns; lossless).

### Notes
- Schedule times in Settings are **UTC**. Default cadence for unset schedules is now what the Settings form shows (downloads hourly, discovery daily 06:00, playlist sync every 6 hours), which differs from the old fixed 2h/6h.
- `scheduled-discovery`, `scheduled-downloads` and `playlist-sync` no longer exist as beat entries; the single `scheduler-tick` replaces them.

### Known follow-ups
- An artist's custom `folder_path` is not read by any download path (they use the sanitized artist name); equal by default.
- Importing a video with no artist at all fails on `videos.artist_id NOT NULL`.
- `collection_maintenance_service` queries `Video.file_size`, which does not exist (the same class of bug as #608).
- Stored `&quot;`-style entities in titles are decoded by the browser where escaped helpers preserve them; a future cleanup could store plain text now that every sink escapes.

## [1.1.8] - 2026-11-23

Bug-fix release: 13 issues reported against 1.1.7 (#604-#610, #612-#617, thanks @neononyx), plus a dependency sweep that includes an upstream PyMySQL security fix. 1125 tests pass; a clean prod-only venv (`requirements.txt` + `requirements-fastapi.txt`) passes `pip check`, and `pip-audit` is clean on all three requirements files.

### Fixed
- **Per-request database sessions (#615).** `get_db()`/`get_db_session()` used a thread-scoped `scoped_session`, so concurrent requests and nested `get_db()` blocks were handed the *same* `Session` and closed it under each other ("Packet sequence number wrong", `_connection_for_bind()` already in progress, 500s on thumbnail grids). Each caller now gets its own session.
- **Downloads ran twice (#605).** The web endpoint downloaded in-process while the Celery poller re-dispatched the same `queued` row 30 seconds later, so two yt-dlp runs collided on one output file. The `Download` row is now claimed atomically before starting; the quality-upgrade path passes its `download_id` too. yt-dlp's per-format intermediates (`.f251.webm`) are never accepted as the final file, and a good `local_path` is never overwritten by a worse result.
- **Batch metadata enrichment always failed (#609).** `batch_enrich_artists_task` lacked `base=CallbackTask`. Eight hand-written `update_state(state="FAILURE", meta=...)` calls were removed: they stored a result Celery could not read back (`KeyError: 'exc_type'`).
- **Streaming a moved file returned 500 (#608).** `Video` has `local_path`, not `file_path`. Fixed in streaming, the video browser, the bulk delete worker and collection maintenance. `cleanup_broken_links()` now *reports* missing files instead of deleting the `Video` rows.
- **New-artist auto enrichment raced the commit (#607).** The enrichment task and thumbnail lookup ran before the artist was committed, so the worker often reported "Artist with ID n not found". The artist is now committed first (all five `process_new_artist` callers).
- **Discovery interval ignored (#616).** Monitored artists were re-searched on YouTube every 30 minutes because `last_discovery` was never recorded on the per-artist path (each search costs 100 quota units). It is now recorded on every path; the bulk path no longer crashes after the first artist and uses each artist's own *Max Videos Per Discovery*.
- **Maximum Quality Limit and Max File Size were ignored (#604).** Downloads were always "best up to 4K". The configured maximum is now a hard height cap and the file-size limit is best-effort. *Minimum* quality is intentionally not enforced (it would make low-resolution-only videos undownloadable).
- **Last.fm track data never used (#617).** `LastFmService.get_track_info()` did not exist; added, and enrichment searches with the cleaned title, so album, per-track genres and play counts are filled.
- **Imported YouTube videos had no YouTube thumbnail (#613).** Imports now store it, and *Refresh Thumbnails* backfills it from the video ID instead of generating an FFmpeg frame. The thumbnail URL is always rebuilt from a validated 11-character ID and never taken from the client.
- **Stale placeholder thumbnails (#614).** Thumbnail responses now send `Cache-Control: no-cache`, so a placeholder no longer sticks in the browser after a real thumbnail exists.
- **HTML-escaped YouTube titles (#612).** `&amp;` / `&#39;` are decoded when API results are parsed. `&lt;` `&gt;` `&quot;` deliberately stay encoded: much of the UI renders titles as HTML. Existing data: see *Maintenance* below.
- **Small bugs (#610).** The scheduler health check always reported "unhealthy" (`SELECT 1` without `text()`); YouTube "Test connection" returned 500 instead of its 400 and kept a stale empty key until restart.
- **yt-dlp could not write its cache in the Docker image (#606, #611 by @neononyx).** `XDG_CACHE_HOME=/app/data/cache` is now set for the supervised programs, so the cache also survives container recreation.

### Maintenance
- **Repair existing escaped titles:** `scripts/fix_escaped_titles.py` unescapes stored titles and renames the files named after them (`.info.json`, subtitles, thumbnails). It is a **dry run by default**; add `--apply` to change anything. Renames are all-or-nothing per video, skipped on conflict, and reversed if the database update fails. Run it first, review the list, and back up the database.
- `scripts/create_admin_user.py` was removed: it hard-coded a password and wrote to the wrong auth store. Use `scripts/reset_admin_credentials.py`.

### Security
- **apprise 2.1.0 → 2.2.0** (#592): upstream release fixes GHSA-cfp4-m43r-v9q4 (medium; YAML config alias-recursion DoS). Not yet in the global advisory DB, so pip-audit doesn't flag 2.1.0. Used only by `src/services/apprise_notification_service.py`; no API changes on that path.

### Dependencies
- alembic 1.18.5 → 1.20.1 (#593): bugfixes, mostly autogenerate/PostgreSQL. In 1.19.2 the CHECK-constraint-by-name autogenerate plugin that 1.19.0 added was switched off by default again. Requires Python >=3.10, SQLAlchemy >=2.0.
- python-multipart 0.0.32 → 0.0.33 (#597; `requirements.txt` pin and `requirements-fastapi.txt` floor): adds opt-in URL-encoded field limits and fixes upload edge cases. Its Python floor is now 3.11, which matches the CI matrix (3.11/3.12) and the image (3.14).
- yarl floor `>=1.24.5` → `>=1.25.1` (#596): quoting/query-parsing bugfixes.
- CI: ruby/setup-ruby 1.336.0 → 1.338.0 (#594, Pages build).
- Verified: 1065 tests pass; a clean venv with only `requirements.txt` + `requirements-fastapi.txt` passes `pip check` and imports the celery app, kombu redis transport, `packaging`, and the bumped packages.
- **PyMySQL 1.2.0 → 1.2.4**: upstream marks 1.2.4 a security fix (GHSA-m75w-33c4-7v8q, not yet in the public advisory database, so pip-audit does not report it); includes server certificate checking when `ssl_verify_identity` is set.
- fastapi 0.162.0 → 0.163.1 (drops Python 3.10 only), pyotp 2.10.0 → 2.12.0, python-dateutil 3.0.0 → 4.0.0 (needs Python >=3.11; only `parser.parse()` is used, verified on ISO `Z` timestamps).

### Not taken
- SQLAlchemy 2.1.8: major bump and CI fails on Python 3.12; revisit after the session changes in #615 have soaked.
- Python 3.15-slim base image: compiled dependencies (mysqlclient, netifaces, opencv, Pillow) unverified on 3.15.

### Known follow-ups
- #622: about 59 frontend sites interpolate titles into HTML without `escapeHtml()` (pre-existing).
- #623: `reset_password.py` enforces a stricter password policy than login and the setup wizard.

## [1.1.7] - 2026-11-06

Hotfix for 1.1.6, whose Docker image crash-looped on startup.

### Fixed
- `packaging` is now pinned (`26.3`) in `requirements.txt`. `kombu` 5.7.0 no longer declares it, but celery's redis transport and `src/services/api_versioning_service.py` / `src/api/fastapi/versioning.py` import it, so a fresh image build had none and fastapi/celery-worker/celery-beat all exited with status 1. The pre-merge test venv masked it because `pytest` pulls in `packaging`.

## [1.1.6] - 2026-11-06 — do not deploy, use 1.1.7

### Security
- Anonymous `POST /api/wizard/skip` flipped a COMPLETED setup to SKIPPED and reopened `/import/start`, `/validate-directory` and `/test-api` without a session (#582, contributed by blurman-ai). SKIPPED now counts as finished; `/skip` returns 409 once setup is done. 12 new tests.

### Dependencies
- pydantic 2.13.4 → 2.14.2 (upstream release fixes 2 security advisories), sentry-sdk 2.73.0, apprise 2.1.0, websockets 17.4, playwright 1.64.1 (dev), CI: ruby/setup-ruby 1.336.0. Supersedes Dependabot #583–#588.

## [1.1.5] - 2026-11-01

Maintenance sweep: consolidates five of six open Dependabot PRs (#576, #577, #578, #580, #581). No open issues, Dependabot alerts, or pip-audit findings at the time of the sweep.

### Dependencies
- **fastapi 0.141.1 → 0.162.0** (#576): audited for the release's behavior changes (omitted `bool` form fields no longer default to `False`; `extra` handling on parameter models). The app uses no `Form(...)` parameters or parameter models, so neither applies. Full test suite passes.
- starlette floor `>=1.6.0` → `>=1.10.0` (#580); python-dotenv 1.2.3 → 1.2.4 (#577).
- **python-dateutil 2.9.0.post0 → 3.0.0** (#578): major bump, but only `dateutil.parser.parse()` is used (`video_discovery_service.py`); the breaking changes are in `tz`/`zoneinfo`/`rrule`. Verified against the ISO-8601 timestamp forms YouTube returns.
- CI: ruby/setup-ruby 1.331.0 → 1.335.0 (#581, Pages build).

### Not taken
- **sphinx 9.1.0 → 9.2.0** (#579) was left out: 9.2.0 requires Python >=3.13, but local dev and the CI matrix run 3.11/3.12, so `pip install -r requirements-dev.txt` fails. Dependabot's CI was green because it never installs the dev requirements. Revisit when CI moves to 3.13+.

### Notes
- The 30 open code-scanning alerts are stale Trivy results from the 2026-10-25 weekly scan (commit `931a498a`, pre-1.1.4); expected to clear on the next weekly scan.

## [1.1.4] - 2026-10-26

Security sweep: Pillow 13, aiohttp 3.14.4. Clears all 30 open Dependabot alerts and 30 code-scanning alerts; pip-audit clean on `requirements.txt`, `requirements-dev.txt`, `requirements-fastapi.txt`.

### Security
- **Pillow 12.3.0 → 13.0.0**: 37 advisories, including several RCE-class heap overflows reachable from user-supplied images (TIFF encode/decode, JPEG encoder, FlashPix) plus decompression-bomb bypasses (SPIDER, MPO/DCX, EPS) and PDF/GIF/BMP/XBM DoS. Major version bump; the thumbnail/image services use no removed APIs and the full test suite passes.
- **aiohttp 3.14.3 → 3.14.4** (#568): 8 advisories (request smuggling via ambiguous framing, multipart file-descriptor exhaustion, `Max-Age` overflow, host-only/`Secure` cookie bypasses, scheme spoofing).

### Dependencies
- uvicorn 0.52.4 → 0.54.0 (#569); black 26.5.1 → 26.10.1 (dev-only; also pinned in `ci-cd.yml`). Reformatting `src/` was a no-op.

> Note: this file has no entries for 1.1.2 and 1.1.3; see `version.json` and the GitHub releases for those.

## [1.1.1] - 2026-09-29

Universal search fixes and YouTube quota handling, plus a dependency/security sweep. Ships together with 1.1.0 (IMVDb removal), which was never tagged separately.

### Security
- **bgutil-ytdlp-pot-provider 1.3.1/1.3.2 → 2.0.0** (Dependabot #536): 2.0.0 fixes an RCE in the PO-token *server* ([GHSA-qpv9-8xfj-xx9m](https://github.com/Brainicism/bgutil-ytdlp-pot-provider/security/advisories/GHSA-qpv9-8xfj-xx9m)) and binds it to localhost instead of 0.0.0.0. Not a plain requirements bump: both `Dockerfile` and `Dockerfile.production` build the server from a pinned, SHA256-verified source tarball (previously 1.3.2), so both were moved to the 2.0.0 tarball and the Python plugin is now pinned exactly (`==2.0.0`, was `>=`) so the client and server cannot drift apart. The app reaches the server at `127.0.0.1:4416` inside the same container, so the localhost-only bind is compatible; Node 22.23.2 satisfies the new `engines` floor (`>=22`).

### Dependencies
- lxml 6.1.1 → 6.1.3 (#535), schedule 1.2.0 → 1.2.2 (#538), pip-audit 2.10.0 → 2.10.1 (#533), bandit 1.7.5 → 1.9.4 (#534, dev), ruby/setup-ruby 1.322.0 → 1.325.0 (#537, Pages workflow). Consolidated into one change; Dependabot #533–#538 closed as superseded.

### Fixed
- **Fix**: YouTube quota tracking. (1) When Google reports the daily quota exceeded (HTTP 429/403 `per day`/`quotaExceeded`), the tracker now records it and every YouTube caller in every process stops calling until the quota day rolls over — previously the local count (successes only, `~1,000` units) could disagree with Google's and the app kept hitting a key Google had already refused. (2) The quota day now follows Pacific time (Google's reset), not the server's. (3) `youtube_service.py` and `async_youtube_service.py` called the API without the tracker; they now check and feed it. (4) Settings "Test connection" no longer spends a 100-unit search per click (a 1-unit lookup, or reports the exhausted state without calling). (5) Title and channel-thumbnail searches now check the budget, and the title search no longer fails on a result item without `id.videoId`.
- **Change**: the universal search box now searches when Enter is pressed instead of after a 300 ms typing pause. Every search also queries YouTube (100 API quota units), so per-keystroke searching was exhausting the daily quota. Also fixed in the live (inline `base.html`) search script: a search started while another was in flight was silently dropped — the latest search now supersedes earlier ones. (The #545 fix for this had landed only in `static/js/universal-search.js`, which is never loaded.)
- **Fix**: universal search reported a YouTube failure (daily quota exhausted, missing API key, API error) as "No results found". The response now carries a `warnings` list and the search box shows it (raw API errors, which can contain request URLs, stay in the server log). Also, `_search_youtube_api` no longer fails the whole search with `KeyError: 'videoId'` when a result item has no `id.videoId` — such items are skipped.
- **Fix (#545)**: universal search didn't search what was typed. (1) The search box dropped any query typed while an earlier request was still in flight (`if (this.isSearching) return;`), so results were for a truncated query like `led zepp` instead of the full text — it now cancels the in-flight request and always searches the latest input, ignoring stale responses. (2) Local search matched the whole query as one substring against video title *or* artist name, so multi-word queries spanning both (`artist song`) found nothing — every term must now match the title or artist name, and punctuation-only tokens (the `-` in `Artist - Song`) are ignored. (3) `%`/`_` typed by the user acted as SQL wildcards — now escaped. (4) The query was lowercased before being forwarded to YouTube — now sent as typed. (5) The YouTube half also appended `official music video`/`live acoustic concert official` to the query, filtered to the Music category and re-ranked by an artist-name heuristic (built for artist discovery), so searching for an artist didn't return what was typed — universal search now uses a new `YouTubeSearchService.search_videos_as_typed()`: one call, exact query, no category filter, YouTube's own relevance order (also halves the quota cost, 100 units instead of 200). Artist discovery is unchanged.

## [1.1.0] - 2026-09-27

IMVDb removal & MusicBrainz video discovery. #520 found IMVDb's `search/videos`/`search/entities` endpoints permanently broken on IMVDb's own infrastructure (confirmed via IMVDb's own official API sandbox — not fixable from MVidarr's side). #522 scoped the dependency (20 live files) and researched replacements; decided 2026-09-22 to remove IMVDb entirely rather than patch around the broken search path, since their infrastructure looks generally unmaintained (API changelog silent since their 2013 beta, edge running ~2018-era nginx).

### Removed
- **IMVDb integration removed entirely** (#520, #521, #522, milestone [v1.1.0](https://github.com/prefect421/mvidarr/milestone/21)): the `IMVDbClient`/`imvdb_service`/`imvdb_discovery_service`/`imvdb_analytics_service` modules, the `/api/imvdb/*` FastAPI router, the `IMVDB_API_KEY` setting and all its UI (Settings, Add Artist/Video modals, artist discovery/bulk-link flows, installation wizard step), and every "Search IMVDb"/"Link to IMVDb" affordance across the frontend. `Artist.imvdb_id`/`Video.imvdb_id` DB columns and the `imvdb_metadata` JSON blob are kept as-is (real historical data, no destructive migration) — they just stop being populated by new activity.
- **Replacement**: official-video identification now comes from `MusicBrainzService.find_official_video()` (#523), using MusicBrainz's curated `music video` and `free streaming` (`video` attribute) recording relationship types — the same crowd-sourced signal IMVDb provided, on infrastructure MVidarr already depends on and that's actively maintained. No API key required; self-throttled to MusicBrainz's 1 request/second public-API limit.
- Landed across #523 (MusicBrainz lookup foundation, plus 2 follow-up correctness fixes in #530/#531) → #524 (migrated `src/services/`) + #525 (migrated `src/api/fastapi/` routes) → #526 (deleted the IMVDb client/service/settings) → #527 (frontend + e2e test cleanup) → this release (#528: docs, changelog, version bump).
- Deleted `scripts/populate_artist_thumbnails.py`: its entire purpose was fetching artist photos from IMVDb's image field, which has no MusicBrainz equivalent (MusicBrainz doesn't host images) — already fully superseded by `artist_thumbnail_search_service.py`'s Spotify/Last.fm/Wikipedia/YouTube pipeline.

### Fixed
- **Fix (#520)**: IMVDb API connection always failed with a 403 (`API key lacks required permissions`), regardless of key validity — `IMVDbClient` authenticated with `Authorization: Bearer <key>`, but IMVDb's API requires the key in an `IMVDB-APP-KEY` header instead. This had been wrong since the project's first commit, so IMVDb search had likely never worked. Fixed prior to the decision to remove IMVDb entirely; superseded by the removal above.
- **Fix**: `artist_detail.html`'s data-completeness scoring counted `imvdb_id` in a denominator that can never be satisfied again, permanently capping every artist's score; `video_detail.html`'s save handler unconditionally sent `imvdb_id: null`, which would have silently wiped real historical data on every save since the backend treats explicit `null` as "clear this field"; `metadata_enrichment_service.py`'s `overall_coverage` averaged across 4 services including the now-frozen `imvdb`, permanently deflating every artist's score (a fully-enriched artist scored 75% instead of 100%) — all three fixed as part of #527, with a new regression test for the coverage-score fix.
- **Fix**: `scripts/index_videos.py` (the documented "more reliable" CLI path for initial video loading) imported the deleted `imvdb_service` module at the top level, crashing on every invocation regardless of which flag was passed — not just its `--test-imvdb` flag. Removed the dead import, the `--test-imvdb` flag, and the OpenAPI tag description in `fastapi_app.py` that still advertised "IMVDb integration" in the live Swagger docs.
- **Fix**: `metadata_source_fetchers.py`'s `gather_all_sources_metadata()` unconditionally called a `get_imvdb_metadata()` helper that referenced a nonexistent `service.imvdb` attribute, silently failing (caught, logged as a warning) on every single artist metadata enrichment run since #526. Removed the dead call and the orphaned function.

### Security
- **Fix (#510)**: A fresh install bootstraps the shared `admin`/`mvidarr` credential, and the nag banner alone let an instance stay on that public default indefinitely. While the stored password still matches the shipped default, state-changing API calls (POST/PUT/PATCH/DELETE under `/api/`) now return `403` with `code: default_password_active`. Pages, reads, playback and the banner keep working, and login/logout/credentials (`/api/auth/`), the installation wizard and health stay open so the password can always be changed. The gate fails open — installs with no simple-auth password (e.g. OAuth-only) or a transient settings error are never locked out — and `ALLOW_DEFAULT_PASSWORD=true` disables it entirely.

### Documentation
- `README.md`, `CLAUDE.md`, and all of `docs/` swept for IMVDb references — replaced with MusicBrainz where accurate, or removed where the described functionality no longer exists (API key setup instructions, connectivity troubleshooting, the Unraid template's `IMVDB_API_KEY` config entry). Historical entries in `CHANGELOG.md` and `docs/archive/` (development journals, past TODO lists) are left untouched — they describe a past state, not current behavior.

## [1.0.4] - 2026-09-19

Issue/PR sweep: 2 issues fixed, Dependabot PRs #512-#516 consolidated, #511 resolved by removing the unused dependency. Zero open Dependabot alerts, zero open code-scanning alerts, pip-audit clean on all three requirements files.

### Security
- **Fix (#509)**: Playlist listing (`GET /api/playlists/`) returned every user's playlists, and `GET /api/playlists/{id}` returned any playlist by ID, regardless of ownership or `is_public` — a read-side gap left over from #500's write-path fix. The list is now filtered to the caller's own + public playlists (admins/managers still see all), and the single-playlist endpoint applies `can_access_playlist()`, returning 404 (not 403) so private playlist IDs can't be probed.

### Fixed
- **Fix (#517)**: The bundled Celery worker crash-looped on startup (`ContentDisallowed: application/x-signed-pickle`) when the Redis broker was shared with another application publishing non-JSON control messages — Celery's startup "mingle" step read them and the JSON-only worker refused them. The worker now runs with `--without-mingle` (MVidarr runs a single worker, so nothing is lost). Added a `CELERY_WORKER_EXTRA_ARGS` environment variable (default empty) for appending extra worker arguments in Docker/Unraid without overriding `supervisord.conf`. Root-cause note: a dedicated Redis DB/instance for MVidarr avoids the foreign messages entirely.

### Dependencies
- PyJWT 2.13.0 → 2.14.0 (#513), zeroconf 0.150.0 → 0.151.3 (#515), tqdm 4.70.0 → 4.70.1 (#512), mysqlclient floor `>=2.2.0` → `>=2.3.0` (#514), ruby/setup-ruby 1.321.0 → 1.322.0 (#516).
- Removed `python-slugify` (#511 proposed a 8.0.4 → 9.0.0 major bump): nothing in `src/` imports it.

### Notes
- Rebuilding a dev/self-hosted instance that sits behind an https reverse proxy recreates the container with the v1.0.2 default `TRUSTED_PROXY_HOSTS=127.0.0.1` unless it is set in that instance's env file — symptom is `/videos` failing with "Blocked loading mixed active content" for `/api/videos/`. Set it to the proxy's peer address (see docs/TROUBLESHOOTING.md and docs/CONFIGURATION_GUIDE.md). Added a reminder comment to `docker-compose.dev.yml`.

Follow-up still open: **#510** (hardcoded `admin`/`mvidarr` bootstrap default) — needs a design decision, tracked separately.

## [1.0.3] - 2026-09-11

Security sweep: closed all 6 open issues (3 security, 1 medium, 2 low). Zero open Dependabot alerts, zero open code-scanning alerts, pip-audit clean on all three requirements files at time of release.

### Security
- **Fix (#500)**: Playlist `update`/`delete`/`add-video`/`remove-video`/`reorder`/`bulk-delete`/`thumbnail-upload`/`dynamic-filter` endpoints performed no ownership check at all (`# Note: Permission check would go here when auth system is implemented`) — any authenticated user could modify or delete any other user's playlist. The originally-filed issue described a related but unused `user_id == 1` placeholder in `playlists_auth.py`; both are now fixed — `can_access_playlist`/`can_modify_playlist` check real ownership plus admin/manager override, and every write-path endpoint calls it.
- **Fix (#501)**: `SECRET_KEY` silently fell back to a hardcoded, public default (`mvidarr-dev-key-change-in-production`) in both the DB-settings and env-var config paths, with no startup validation — any instance that hadn't explicitly set one signed sessions with a key published in this repo. Now generates and persists a random key on first run in both paths, and the first-run `.env` template embeds a generated key instead of a literal placeholder. Also added an `is_safe_path()` base-dir guard on `video_indexing.py`'s `preview_indexing` endpoint (the one path-accepting, non-admin-gated route).
- **Fix (#499)**: `reset_admin_credentials.py` (the documented recovery script) hardcoded a shared `mvidarr` password and hashed it with raw SHA-256 — incompatible with the real login path's `werkzeug` hash format, so running the "reset" would have left the account unable to log in at all. Now generates a random password and hashes it correctly. Deleted the orphaned `simple_auth_migration.py` (superseded by Alembic, no callers).

### Fixed
- **#497**: Two-Factor Authentication, OAuth Login Providers, and the OAuth Signup Allowlist lived in the default-visible General tab in Settings, ahead of anything gated behind the existing "Show Advanced Settings" toggle. Moved into the Advanced-gated Security tab.
- **#498**: Downloads/Music Videos/Thumbnails directory fields in Settings had no placeholder or example value.
- **#496**: Icon-only Edit/Delete artist buttons and thumbnail-delete overlay buttons had no `aria-label`, so screen readers announced the raw emoji glyph instead of a meaningful name.
- **#502**: Bare `except:` clauses in `genres.py` and `monitor.py` replaced with narrow/`Exception` catches; dropped the `ast.literal_eval` branch in `parse_genre_string()` in favor of the existing JSON/comma-split paths; removed the dead `import pickle` from `media_cache_manager.py`.

### Dependencies
- click 8.4.2 → 8.5.0, sentry-sdk 2.66.1 → 2.68.1, SQLAlchemy 2.0.51 → 2.0.52, pydantic-settings 2.14.2 → 2.15.0, typing-inspection ≥0.4.2 → ≥0.4.4 — all routine, CI-green, no CVEs.

Follow-ups filed, not fixed in this release (real design decisions, not drop-in patches):
- **#509**: playlist *listing* still shows every user's playlists regardless of ownership/`is_public` — a read-side gap distinct from #500's write-path bypass.
- **#510**: `init_db.py`'s fresh-install bootstrap still writes a hardcoded `admin`/`mvidarr` default (mitigated by an existing nag-banner check, unlike #499's three findings) — found while verifying README accuracy; needs a decision on the right fix, not just a randomize-it patch.

### Documentation
- **`TRUSTED_PROXY_HOSTS` reverse-proxy setup gap closed**: found live on prod (`mvidarr.prefect42.com`) — the v1.0.2 (#488) hardening that made `TRUSTED_PROXY_HOSTS` default to loopback-only was correct, but nothing documented that deployers behind a reverse proxy must set it, so `/videos` failed to load entirely (browser blocked `/api/*` calls as mixed active content once an unset proxy trust made FastAPI emit `http://` redirect URLs on an `https://` page). Also documented a same-Docker-host gotcha: a proxy that reaches MVidarr via its *published port* rather than a shared Docker network gets NAT'd to the bridge gateway IP, not its own container IP — trusting the proxy's real IP silently never matches in that topology. Added guidance + a `/proc/net/tcp` diagnostic one-liner to `.env.example`, `docs/CONFIGURATION_GUIDE.md`, `docs/TROUBLESHOOTING.md`, and `README.md`. No code changes; deployment/config-only.

### Removed
- **Repo cleanup**: Removed stale/orphaned files accumulated since the pre-1.0 "MVidarr Enhanced" era and never cleaned up:
  - `docs/pdf/` (97MB of PDFs branded with the old "MVidarr Enhanced" name, unreferenced anywhere)
  - `docs/_tabs/` — an entire dead Jekyll page collection left over from a Chirpy-theme trial; the site has used Minima (per `docs/_config.yml`) since, and Minima never reads `_tabs/`. Contained 5 stale duplicate pages with broken links.
  - 12 orphaned files inside `docs/archive/` not linked even from the curated archive index in `docs/documentation.md` (old strategic-pivot/QA-plan/completion docs, a duplicate archive README, a stray `to-do.md`)
  - 9 orphaned one-off completion-report docs from `docs/` root never linked from the doc site nav (`FAVICON_IMPLEMENTATION_COMPLETE.md`, `PDF_DOCUMENTATION_COMPLETE.md`, `MVTV_PLAYER_FIX_SUMMARY.md`, `PHASE3_VALIDATION_GUIDE.md`, `SCREENSHOTS-NEEDED.md`, `v0.10.1_PROJECT_PLAN.md`, `CLEAN_DATABASE_VIDEOS.md`, `INSTALLATION_WIZARD_SPEC.md`, `DOCUMENTATION-SUMMARY.md`)
  - 4 `tests/DISABLED_test_*.py` files (already excluded from pytest collection by filename, effectively dead code)
  - `examples/index_enhanced.html`, `examples/settings_page.html` (old-branding, unreferenced)
  - Stray untracked files: `examples/loginpage.png`, a misnamed screenshot in `docs/screenshots/`, an empty `data/database/.initialized` marker
- **License conflict fixed**: `LICENSE` (MIT) and `LICENSE.md` (GPLv3) were both committed with genuinely different license text. Confirmed MIT is correct; removed `LICENSE.md`.
- **Duplicate Unraid template resolved**: `unraid-template.xml` and `unraid-template-7.2.0.xml` had diverged (support URL, min-version requirements). The 7.2.0 content is current; it's now the sole `unraid-template.xml` (the filename `docs/UNRAID_INSTALLATION.md` and `docs/installation.md` link to).
- Not touched this pass (flagged for follow-up): `alembic/` appears vestigial (one migration whose effect is already covered by `Base.metadata.create_all()`; all 26 real schema changes since have gone through the separate hand-rolled `migrations/` runner instead) but removing it cleanly requires also patching the alembic-based check in `src/api/fastapi/health.py` — deferred as a code change rather than a file cleanup. Also flagged: several `docs/*.md` files link to files that don't exist (doc rot); ~15 one-off `fix_*`/`backfill_*` scripts in `scripts/` not yet audited for staleness.

### Changed
- **Merged 4 overlapping performance docs into one**: `PERFORMANCE_OPTIMIZATION.md`, `PERFORMANCE_OPTIMIZATION_ANALYSIS.md`, and `PERFORMANCE_REGRESSION_PREVENTION.md` are gone; their durable content was folded into `PERFORMANCE_MONITORING.md` (kept under that name since `ARCHITECTURE.md`, `MONITORING.md`, and `BUILD_PROCESS.md` all link to it). In the process, corrected content that had drifted from the actual FastAPI code: the monitoring API section documented Flask-era endpoints (`/api/performance/stats`, `/slow`, `/summary`, `/log-summary`) that no longer exist — replaced with the real current routes in `src/api/fastapi/performance.py` (`/`, `/system`, `/cache`, `/endpoints`, `/trends`, `/cache/clear`, `/health`) and their actual auth requirements. The `@monitor_performance` decorator examples referenced API route names (`api.videos.search`) that were never real; replaced with real current usage sites in the service layer (`video_quality_service.py`, `dynamic_playlist_service.py`, etc). Dropped point-in-time "Issue #68" project narrative (executive summaries, phase timelines, monthly-report templates) that had no reference value once the work it described was done.

## [1.0.2] - 2026-09-03

Security sweep: zero open Dependabot alerts, zero open code-scanning alerts, pip-audit clean on all three requirements files at time of release.

### Security
- **Fix (#488)**: CORS `allow_origins` was hardcoded to the maintainer's old personal LAN IP (`192.168.1.145`) and didn't match any of this project's actual environments. Now configurable via `CORS_ALLOWED_ORIGINS` (comma-separated env var), documented in `.env.example`, defaulting to localhost/127.0.0.1 on the dev/Docker/prod ports plus the documented reverse-proxy origin.
- **Fix (#488)**: `TRUSTED_PROXY_HOSTS` defaulted to `"*"`, trusting `X-Forwarded-For`/`X-Forwarded-Proto` from any peer. A client reaching FastAPI directly (no reverse proxy in front) could spoof its IP to bypass the rate limiter and forge the source IP in login/2FA audit logs. Now defaults to loopback-only; deployments behind a reverse proxy must set it explicitly.

### Fixed
- **#487**: Added a "UI Preferences" section to Settings (General tab) with a button to re-enable the MKV transcoding notice after a permanent "Don't show this again" dismissal — previously required clearing `localStorage` via DevTools.

## [1.0.1] - 2026-08-28

Security sweep: zero open Dependabot alerts, zero open code-scanning alerts, pip-audit clean on all three requirements files at time of release.

### Security
- **Duplicate Video Race (#377)**: Added a DB-level unique constraint on `videos.youtube_id` (migration 024) to close a race where two concurrent imports/discoveries of the same YouTube video could each pass the "does this video already exist" pre-check and create two separate rows, each independently triggering its own download. `videos.imvdb_id` already had this protection; `youtube_id` did not.

### Fixed
- **MKV transcoding notice not dismissible (#485)**: the "MKV file detected" banner on the video detail page had no way to dismiss it and reappeared on every MKV video's page. Added a close (×) button plus a "Don't show this again" option persisted via `localStorage`. Code review on the initial fix (PR #486) caught a real follow-up bug: the close button's dismissal only touched the live DOM node, so any same-page refresh (starting a download, enhancing metadata, saving an edit, a quality upgrade all call `loadVideoDetails()` again) silently brought the notice back. Fixed with a page-scoped dismissal flag that survives re-renders within the same view.
- **Dockerfile.production missing Node.js/pot-provider**: the multi-stage production Dockerfile — the one CI actually builds and publishes to ghcr.io — never received the Node 22 / bgutil-ytdlp-pot-provider additions that the single-stage `Dockerfile` got in #452, causing pot-provider to crash-loop with exit 127 on every boot in production (PO tokens silently unavailable for the container's whole life). Backported into the multi-stage build so the published image stays small.
- **CI: unpinned isort silently broke the required CI/CD Pipeline check**: isort was never version-pinned (unlike black, which is pinned everywhere for the same reason), so CI always installed whatever was newest. isort 9.0.0 changed how it collapses multi-import blocks vs 8.0.1, flagging 6 unrelated files as "incorrectly sorted." Reformatted and pinned isort in both `requirements-dev.txt` and `ci-cd.yml`.
- **Video Discovery Dedup**: `_store_discovered_video()`'s dedup check is now global on `youtube_id` instead of scoped per-artist, matching the new global uniqueness constraint. A video legitimately found under two different artists (e.g. a collaboration) is now correctly recognized as already existing instead of raising `IntegrityError` and silently discarding the rest of that artist's discovery run.
- **Bulk Download Revert Path**: `bulk_download_videos()` now reverts a claimed video back to its real pre-claim status if creating its `Download` row or dispatching it fails, instead of leaving it stranded at `DOWNLOADING` forever. The per-video commit also moved from once at the end of the whole batch to immediately after each video's `Download` row is staged, narrowing a commit failure's blast radius from the whole batch to one video.
- **IMVDb Import Duplicate Handling**: `import_from_imvdb()`'s `IntegrityError` handler now re-queries by `imvdb_id` *or* `youtube_id` (previously `imvdb_id` only), so importing the IMVDb record for a video already discovered via YouTube returns "already exists" instead of a 500.

### Changed
- fastapi 0.139.0 → 0.141.1 (#484), uvicorn 0.52.3 → 0.52.4 (#482), python-dotenv 1.2.2 → 1.2.3 (#481), humanize 4.9.0 → 4.16.0 (#480, dev-only mypy 2.1.0 → 2.3.1 also in #483)
- Note: `humanize` was found during #480's code review to be unused anywhere in the codebase — flagged for removal in a future cleanup rather than continuing to version-bump a dead dependency

### Migration Notes
- Migration 024 now **auto-resolves** any pre-existing duplicate `youtube_id` values instead of refusing to start the application until an operator manually runs remediation SQL. For each group of duplicates it keeps `youtube_id` on whichever row actually has a downloaded file (falling back to `status == DOWNLOADED`, then the oldest row) and clears it — never deletes the row — on the rest, printing exactly what it did. No pre-flight check needed before upgrading.

## [1.0.0] - 2026-08-17

First production-ready release. Gated on (per the v1.0.0 GitHub milestone): RBAC actually enforced, a working/modern login page (OAuth reachable, no dead placeholder), and auth-path test coverage — all closed. See GitHub milestone "v1.0.0" for the complete issue list.

### Added
- OAuth login (Authentik, Google, GitHub) alongside password auth, with a signup allowlist and admin-only new-account policy
- Two-Factor Authentication (TOTP + backup codes) and a password reset flow
- Native Discord and Apprise notification providers, wired to real download/artist activity (not just a manual test endpoint)
- "Recently Found" videos view (#316) — one-click view on the Videos page showing all videos sorted by `date_added` desc regardless of status, via a new button plus a shareable deep-link URL (`?sort_by=date_added&sort_order=desc&status=`)
- Live artist thumbnail sourcing (Spotify/Last.fm tried before Wikipedia)
- Login page redesign: paired rotating background/logo art, real OAuth provider buttons, scrollable card, fixed logo panel width

### Security
- Real RBAC enforcement — role checks were previously decorative; every session was hardcoded to admin
- Fixed a privilege-escalation bug in Authentik group-role mapping
- Rolling security dependency updates absorbed ahead of release, matching the fixes independently released on `main` as v0.12.20–v0.12.24: aiohttp 3.14.3 (CVE-2026-69244, CVE-2026-69243, CVE-2026-59881), lxml 6.1.1 (GHSA-4jhm-jv67-739f, CVE-2025-7424, CVE-2025-11731), aiomysql (GHSA-r397-ff8c-wv2g)

### Fixed
- **Duplicate concurrent download dispatch race (#329)**: `bulk_download_wanted_videos()` (FastAPI) and `download_all_wanted_videos_internal()` (Celery) could both dispatch the same WANTED video, with the loser silently overwriting the winner's result — including overwriting a real successful download back to FAILED — and firing a false download-failed webhook. Fixed via a new atomic `claim_video_for_download()` helper (row-locked `UPDATE ... WHERE status='WANTED'`) plus a defensive already-DOWNLOADED guard (which had shipped as dead code due to an enum-vs-string `.value` comparison bug, caught and fixed in final review) that also suppresses the false webhook
- "Stop Download" 400 error — queue ids from videos are now unambiguously tagged (`video_123`) and routed to the right table instead of always being looked up as a `Download` row
- "Force Clear All" now also resets orphaned stuck videos with no backing `Download` row
- Misleading "no stuck downloads found" message — backend now returns the real cleared count
- Numerous live-testing fixes: 2FA audit logging, OAuth callback error handling, Videos-page pagination dropping active filters, webhook URL credential logging, header username display, Edit Webhook modal scroll

## [0.12.19] - 2026-07-16

Core fix contributed by **@Ktell123** in [#282](https://github.com/prefect421/mvidarr/pull/282) — thank you!

### Fixed
- **Anti-detection setting ignored**: `enable_aggressive_anti_detection` was read with `settings.get()`, which returns the string `'False'` — truthy in Python — forcing AGGRESSIVE anti-detection (and the Android YouTube client) on every download and capping quality at ~360p. Now uses `settings.get_bool()`.
- **Dead YouTube URL recovery**: when a stored YouTube URL is private, unavailable, or terminated, MVidarr now searches for an official alternate upload, persists the new URL, and retries the download once.
- **Retry file-preservation bug** (found in code review): the low-res retry logic deleted the original download's file before confirming the retry actually succeeded or was better, so a failed or worse retry could report success while pointing at a deleted file. Fixed, with 16 new unit tests covering the retry paths.

### Changed
- **Player client priority**: prefer `web,mweb,tv` YouTube clients over android-first clients that hide adaptive HD/4K formats
- **Format selection**: yt-dlp Node JS runtime + resolution-first format sort (`-S res,br`), improved `best` format string, and an automatic MODERATE retry when an escalated (AGGRESSIVE/STEALTH) download still lands at ≤360p

## [0.12.18] - 2026-07-05

All clear — zero CVEs, zero Dependabot security alerts, zero code scanning alerts.

### Changed
- fastapi 0.138.1 → 0.139.0, Pillow 12.2.0 → 12.3.0, opencv-python-headless >=4.13.0.92 → >=5.0.0.93
- click 8.1.7 → 8.4.2, tqdm 4.66.3 → 4.68.3, ruby/setup-ruby 1.314.0 → 1.315.0

### Fixed
- release.yml now tolerates pre-existing release tags (skips create if already exists)

## [0.12.17] - 2026-06-27

### Security
- GHSA-4xgf-cpjx-pc3j (MEDIUM): pydantic-settings 2.14.1 → 2.14.2 — `NestedSecretsSettingsSource` symlink traversal — also fixed in requirements-fastapi.txt (pre-existing stale pin was silently downgrading httpx in Docker)

### Changed
- fastapi 0.136.3 → 0.138.1, alembic 1.18.4 → 1.18.5, httpx 0.25.2 → 0.28.1, python-slugify 8.0.1 → 8.0.4
- mypy 1.7.1 → 2.1.0 (dev, major version — local dev tool only, not run in CI)
- CI: actions/cache v5 → v6 (ESM migration), ruby/setup-ruby 1.313.0 → 1.314.0

## [0.12.16] - 2026-06-19

### Security
- CVE-2026-53539 (HIGH, CVSS 7.5): python-multipart 0.0.27 → 0.0.32 — quadratic CPU DoS via semicolon separators
- Dependabot #20 (MEDIUM, CVSS 6.1): bleach 6.1.0 → 6.4.0 — `formaction` URI scheme bypass
- CVE-2026-53538/53537/45152 (LOW): python-multipart — parameter smuggling + buffer fixes
- Dependabot #19 (LOW): bleach — Unicode >U+00A0 URI sanitization bypass

### Changed
- sentry-sdk 2.8.0 → 2.63.0 (FastAPI 0.137 compat fix), starlette floor >=1.2.1 → >=1.3.1
- CI: actions/checkout v6 → v7 (8 active workflows; blocks unsafe fork PR checkout)

## [0.12.15] - 2026-06-06

### Security
- CVE-2026-34993: aiohttp 3.13.4 → 3.14.0 — `CookieJar.load()` deserialization → arbitrary code execution (MEDIUM)
- CVE-2026-47265: aiohttp 3.13.4 → 3.14.0 — per-request cookies leaked via cross-origin redirect (MEDIUM)

### Changed
- bcrypt 4.1.2 → 5.0.0 (breaking: passwords >72 bytes raise ValueError; guard added in auth service)
- requests 2.33.0 → 2.34.2, alembic 1.13.1 → 1.18.4, zeroconf 0.149.7 → 0.149.16
- CI: GitHub Actions Node 24 — docker/metadata-action@v6, upload-pages-artifact@v5, labeler@v6, label-actions@v5, lock-threads@v6

## [0.12.14] - 2026-06-02

### Security
- PYSEC-2026-179/178/177/176/175: PyJWT 2.12.0 → 2.13.0 — HMAC algorithm confusion, detached JWS DoS, unbounded JWKS fetches (unauthenticated DoS), algorithm allow-list bypass via PyJWK, PyJWKClient SSRF via file://, ftp://, data://

### Fixed
- 3 stale Trivy code scanning alerts (zeroconf CVE-2026-47180/83/84) cleared via fresh scan

## [0.12.13] - 2026-06-01

### Fixed
- **Video streaming 404 errors**: `find_relocated_video()` used `getattr()` returning `None`, silently ignoring `local_path`; path resolution now tries both CWD-relative and `BASE_DIR`-anchored paths for relative `local_path` values in Docker. Both `stream` and `stream-transcode` endpoints patched.

## [0.12.12] - 2026-06-01

### Changed
- Python base image 3.12-slim → 3.14-slim (verified: netifaces, mysqlclient, moviepy compile cleanly)
- aiofiles 23.2.1 → 25.1.0, starlette ≥1.2.1, python-dateutil 2.9.0.post0, werkzeug 3.1.8, PyYAML 6.0.3
- CI: GitHub Actions upgraded to Node.js 24 — checkout@v6, login-action@v4, build-push-action@v7, github-script@v9, deploy-pages@v5

## [0.12.11] - 2026-06-01

### Security
- CVE-2026-47180, CVE-2026-47183, CVE-2026-47184: zeroconf 0.132.2 → 0.149.7 — LAN-local DoS/OOM via mDNS flood
- PYSEC-2026-161: starlette ≥1.0.1 — Host header injection / authentication bypass

### Changed
- fastapi 0.123.0 → 0.136.3 (required for starlette 1.x), pydantic 2.5.0 → 2.13.4, pydantic-settings 2.1.0 → 2.14.1
- typing-inspection ≥0.4.2 (new fastapi 0.136.3 requirement)
- CI: GitHub Actions v4 → Node.js 24 (checkout@v5, cache@v5, setup-python@v6, upload-artifact@v7, codecov@v6); fixed codecov `file:` → `files:` input rename
- Incorporates Dependabot PR #213 (zeroconf) into dev branch

## [0.12.10] - 2026-05-16

### Security
- CVE-2026-44432 (HIGH, CVSS 7.5): urllib3 2.6.3 → 2.7.0 — decompression-bomb bypass
- CVE-2026-44431 (HIGH, CVSS 5.3): urllib3 2.6.3 → 2.7.0 — sensitive header forwarding

### Fixed
- pytest-asyncio 0.23.8 → 1.3.0 (0.x incompatible with pytest 9.x, broke pip-audit + test suite)
- pytest-playwright 0.4.3 → 0.7.2 (required for pytest 9.x compatibility)
- Dockerfile: added `--timeout 120` to pip install for reliable builds on slow connections

## [0.12.9] - 2026-05-11

### Changed
- Reduced YouTube searches from 4 to 2 per artist for quota efficiency
- Quota enforcement with file locking in YouTubeQuotaTracker
- Per-artist `last_discovery` now committed after each artist to survive interrupted runs

## [0.12.8] - 2026-05-07

### Security
- CVE-2026-41066 (HIGH): lxml 4.9.3 → 6.1.0 — XXE local file read
- CVE-2026-42561 (MEDIUM): python-multipart 0.0.26 → 0.0.27 — DoS header parsing
- CVE-2026-28684 (MEDIUM): python-dotenv 1.0.0 → 1.2.2 — symlink arbitrary file overwrite

### Fixed
- Broken `-r requirements-prod.txt` include in `requirements-dev.txt` → `-r requirements.txt`
- Import ordering corrected across `src/` for CI compliance

## [0.12.7] - 2026-04-16

### Security
- 5 CVEs resolved (python-multipart, Pillow, pytest)

### Removed
- sphinx from production runtime (dev-only)

### Changed
- pytest-cov 4.1.0 → 7.1.0 for pytest 9.x compatibility

## [0.12.6] - 2026-04-09

### Security
- CVE-2026-25645: requests 2.32.4 → 2.33.0 — predictable temporary file creation (MEDIUM)
- CVE-2026-22815/34513-34520: aiohttp 3.13.3 → 3.13.4 — multiple DoS and injection fixes (12 CVEs total resolved)

## [0.12.5] - 2026-03-19

### Security
- CVE-2026-32597: PyJWT 2.8.0 → 2.12.0 (missing `crit` header validation)
- CVE-2026-32274: black 24.3.0 → 26.3.1 (arbitrary cache file write) — removed black from runtime requirements (dev tool only)

### Fixed
- Docker `git_branch` always unknown — version.json now read first in health endpoint
- Docker ERROR log spam from missing git binary on every health check
- Installation wizard credentials now applied to login (#199)
- Thumbnail download on video completion (#200)

## [0.12.4] - 2026-02-26

### Security
- CVE-2026-27205: Flask 3.1.1→3.1.3 in docker/monitor (Vary: Cookie)
- CVE-2026-27199: werkzeug→3.1.6 (Windows device names in safe_join)
- CVE-2026-25990: Pillow→12.1.1 (out-of-bounds write on PSD images)
- Replaced python-jose/ecdsa (CVE-2024-23342) with PyJWT

### Fixed
- Celery connection check no longer hangs — 2s timeout + ps fallback
- `trigger/discovery` and `trigger/downloads` no longer 500 after 19s timeout
- Metadata enrichment endpoints no longer block the async event loop
- Job progress bar stuck at 0% — nested progress object now parsed correctly
- Job completion not detected — status normalized to lowercase
- Auto-download scheduling priority was computed but then discarded; `auto_download_max_videos` raised from 10 → 50
- Pre-v0.10.1 artists with NULL `download_enabled` excluded from download queue
- MONITORED videos never promoted to WANTED when artist enables auto_download
- Plain "Artist - Song" titles classified as None type, blocked by `allowed_video_types`
- Videos no longer set to WANTED for monitor-only artists
- `allowed_video_types` and 20+ other artist fields now save correctly

### Changed
- Migration 004: backfill NULL Scheduler V2 fields for all existing artists
- Default: Official Music Video pre-selected for all artists

## [0.12.3] - 2026-02-16

### Fixed
- **Playlist Sync - VEVO Names**: Channel names like "KornVEVO" and "tenaciousDVEVO" are now cleaned to "Korn" and "tenaciousD" before artist lookup and creation, preventing duplicate artists with ugly YouTube suffixes
- **Celery Task Logging**: All scheduled task logs (playlist sync, discovery, downloads) were silently dropped because `setup_logging()` only runs in the FastAPI process. Added `after_setup_logger` signal handler in Celery worker to configure `mvidarr.*` loggers with proper handlers
- **Logger Namespace**: Added "src" to configured logger namespaces so Celery task loggers using `get_task_logger(__name__)` get file and console handlers in the FastAPI process

### Changed
- **Artist Name Cleanup**: New `_clean_channel_name()` method strips common YouTube channel suffixes (VEVO, Official, Music, Records, Channel, TV) case-insensitively before searching for or creating artists during playlist sync

## [0.12.2] - 2026-02-14

### Security
- **Authentication**: Added authentication to 36 unprotected API endpoints across 6 files
- **Global 401 Interceptor**: Unauthenticated users now redirected to login page instead of seeing error counts

### Fixed
- **Video Discovery**: Discovery no longer sets videos to WANTED when artist `auto_download` is disabled
- **Artist Deletion**: Fixed 500 error from orphaned playlist/download foreign key references
- **Playlist Sync**: YouTube monitored playlists now auto-sync every 6 hours via scheduled task
- **Playlist Sync**: Fixed session detachment when creating new artists during sync
- **Playlist Video Count**: Fixed video count not reflecting all videos in monitored playlists

### Removed
- Obsolete po-token-provider supervisord process causing FATAL crashes on startup

### Infrastructure
- bgutil-ytdlp-pot-provider updated to v1.2.2 (Rust-based yt-dlp plugin)

## [0.12.1] - 2026-02-12

### Fixed
- **Login Page**: Fixed POSTing to removed `/test-login` endpoint
- **WAF False Positives**: Fixed blocking of URLs, cookies, Range headers
- **Video Streaming**: Range header no longer blocked by security middleware
- **Playlist Sync**: Fixed not detecting new videos in YouTube playlists
- **Auth Bridge**: Fixed Flask-to-FastAPI session bridge for consistent authentication
- **Rate Limiting**: Set to 300/min with static files exempt

### Changed
- CI/CD: 28 files reformatted with black 24.3.0

## [0.12.0] - 2026-02-11

### Security
- Consolidated auth system (SimpleAuth + SessionStore)
- Removed backdoor endpoints (`/test-login`, credential reset)
- Upgraded passwords from SHA-256 to bcrypt with lazy migration
- SSRF protection, safe tar extraction, upload sanitization
- Redis authentication, secure cookies, restricted proxy hosts
- 49 vulnerabilities fixed (8 critical, 12 high, 16 medium, 13 low)

## [0.11.9] - 2026-02-05

### Security
- **CVE-2026-24486**: Updated python-multipart 0.0.20 → 0.0.22 (path traversal vulnerability)
- **CVE-2026-21441**: Updated urllib3 2.6.0 → 2.6.3 (decompression-bomb bypass on redirects)
- **CVE-2025-69223/24/25/26/27/28/29/30**: Updated aiohttp 3.12.14 → 3.13.3 (zip bomb + multiple DoS vulnerabilities)
- **CVE-2026-21860**: Updated werkzeug 3.1.4 → 3.1.5 (Windows device names bypass)

### Fixed
- **Video Quality**: Downloads now respect user's `max_video_quality` database setting instead of defaulting to 360p
- **YouTube Discovery**: Fixed API key caching bug that caused discovery to return 0 results despite valid API key
- **Format Selection**: Added `-S` format sorting to prioritize resolution over bitrate

### Changed
- **Video Downloads**: TV client now falls back to web client for more format options
- **YouTube Cache**: Bumped cache version to invalidate stale empty results from API key bug

## [0.11.8] - 2026-02-04

### Fixed - Thumbnail System Overhaul
- **Manual Thumbnail Setting**: Fixed artist thumbnail setting failing silently - frontend now displays actual API error messages
- **Bulk Scan Validation**: Scan now validates thumbnail files actually exist on disk before skipping artists
- **Stale Path Cleanup**: Automatic cleanup of `thumbnail_path` database values pointing to non-existent files
- **Wikimedia 403/429 Errors**: Browser-like headers for Wikipedia/Wikimedia downloads to avoid blocking
- **Error Display**: Frontend properly shows `data.detail` from FastAPI error responses

### Changed
- **Search Priority**: Google Images now searched first for artist thumbnails, then Wikipedia, then YouTube
- **Rate Limiting**: Added 1-second delay between artists in bulk scan to avoid API throttling
- **Wikimedia Headers**: Uses full browser-like headers including Referer and Sec-Fetch headers

### Added
- **REDIS_HOST**: New environment variable for external Redis server hostname (PR #189)
- **REDIS_PORT**: New environment variable for external Redis server port (PR #189)

### Metrics
- Bulk scan success improved from 0% to 87% (231/264 artists)

## [0.11.7] - 2026-02-02

### Added
- Per-artist video type filtering for autodownload (Issue #191)
- Extended YouTube discovery for live performances, concerts, acoustic versions
- Increased max_videos_per_discovery from 5 to 50

### Fixed
- Blacklist not saving info when deleting videos (Issue #190)
- Download completion callback not updating records
- Download History not showing completed downloads

### Changed
- API optimization for improved performance and response times

## [0.10.1] - 2024-12-22

### Added - Scheduler V2 Complete Implementation

#### Phase 1: Core Infrastructure
- **Celery Integration**: Production-grade distributed task scheduling with Celery Beat
- **Redis Backend**: Message broker and result backend for reliable task execution
- **Database Models**: New `ScheduledJob` model for comprehensive job tracking
- **Service Layer**: `SchedulerServiceV2` managing all scheduling operations
- **Task Definitions**:
  - `scheduled_discovery_task` - Automated artist video discovery
  - `artist_specific_discovery_task` - Per-artist discovery with custom intervals
  - `scheduled_downloads_task` - Priority-based batch downloads
  - `retry_failed_downloads_task` - Exponential backoff retry mechanism
  - `scheduler_health_check_task` - System health monitoring
- **Configuration System**: 20+ settings for fine-tuned scheduler control

#### Phase 2: Per-Artist Scheduling
- **Artist Scheduling Fields**: 7 new database columns for per-artist configuration
  - `discovery_interval_hours` - Custom discovery intervals
  - `discovery_enabled` / `download_enabled` - Individual control
  - `last_discovery` / `last_download` - Activity tracking
  - `max_videos_per_discovery` - Rate limiting
  - `schedule_priority` - High/medium/low priority levels
- **Download Retry System**: Enhanced retry tracking with exponential backoff
  - `retry_count`, `last_attempt`, `last_error`, `next_retry_at` fields
  - Automatic retry scheduling for failed downloads

#### Phase 3: REST API (23 Endpoints)
- **Scheduler Control API** (`/api/v2/scheduler`):
  - `GET /status` - Comprehensive scheduler status and statistics
  - `POST /start` - Start scheduler service
  - `POST /stop` - Stop scheduler service
  - `POST /trigger/discovery` - Manual discovery trigger (global or per-artist)
  - `POST /trigger/downloads` - Manual download trigger
  - `GET /schedules` - View all configured schedules
  - `PUT /schedules/{name}` - Update schedule configuration
  - `GET /health` - Health check endpoint

- **Job Management API** (`/api/v2/jobs`):
  - `GET /scheduled` - List jobs with filtering and pagination
  - `GET /scheduled/{id}` - Get detailed job information
  - `POST /scheduled/{id}/retry` - Retry failed job
  - `POST /scheduled/{id}/cancel` - Cancel running job
  - `GET /statistics` - Job statistics with time range filtering
  - `GET /history` - Historical job data export
  - `DELETE /cleanup` - Cleanup old completed jobs

- **Artist Scheduling API** (`/api/artists/{id}/scheduling`):
  - `GET /api/artists/{id}/scheduling` - Get artist scheduling config
  - `PUT /api/artists/{id}/scheduling` - Update artist scheduling config
  - `DELETE /api/artists/{id}/scheduling` - Reset to defaults
  - `GET /api/artists/{id}/jobs` - Get artist-specific job history

#### Phase 4: Job Tracking & Monitoring
- **Comprehensive Job Tracking**:
  - Job lifecycle management (pending → running → completed/failed)
  - Celery task ID correlation for distributed debugging
  - Execution time tracking and performance metrics
  - Error message capture with full traceback
  - Retry attempt tracking with exponential backoff
  - Result summaries in JSON format (videos found, downloads queued, etc.)
- **Database Schema Enhancements**:
  - 15+ indexed columns for fast queries
  - Composite indexes for common filter patterns
  - Automatic timestamp management
  - Orphan job detection and cleanup
- **Statistics & Analytics**:
  - 24-hour rolling statistics
  - Success/failure rates by job type
  - Average execution times
  - Artist-specific performance metrics
  - System health indicators

#### Phase 5: Frontend Integration
- **Scheduler Dashboard** (`/scheduler/dashboard`):
  - Real-time scheduler status monitoring
  - Start/stop controls with confirmation
  - Manual trigger buttons for discovery and downloads
  - 24-hour statistics dashboard
  - Active schedules display with next run times
  - System health indicators (Celery, Redis, database)
  - Recent jobs preview with status
  - Auto-refresh every 30 seconds
- **Scheduled Jobs Monitor** (`/scheduler/jobs`):
  - Advanced filtering (status, type, artist, date range)
  - Server-side pagination (50 jobs per page)
  - Job details modal with full information
  - Retry failed jobs with one click
  - Cancel running jobs
  - Bulk cleanup for old completed jobs
  - Export capabilities for job history
  - Responsive design for mobile devices
- **Frontend Assets**:
  - `scheduler-dashboard.js` - Dashboard interactions and API calls
  - `scheduled-jobs.js` - Job list management and filtering
  - `scheduler.css` - Shared responsive styling with dark mode support

#### Phase 6: Migration & Cleanup
- **Legacy Code Removal**:
  - Removed `src/services/scheduler_service.py` (thread-based scheduler)
  - Removed `src/services/enhanced_scheduler_service.py` (interim solution)
  - Removed `src/api/fastapi/enhanced_scheduler.py` (old API endpoints)
- **Migration Tools**:
  - `scripts/migrate_to_scheduler_v2.py` - Data migration script
    - Dry-run mode for safe preview
    - Sets default values for new fields
    - Validates data integrity
    - Detailed migration reporting
  - `scripts/verify_scheduler_v2_migration.py` - Verification script
    - Schema validation
    - Artist data validation
    - Download field validation
    - Orphaned job detection
    - Comprehensive verification report
- **Documentation**:
  - `docs/SCHEDULER_V2.md` - Complete technical documentation (600+ lines)
    - System architecture with diagrams
    - Database schema details
    - All 23 API endpoints with examples
    - Configuration guide (global and per-artist)
    - Troubleshooting section
    - FAQ with 10+ common questions
  - `docs/MIGRATION_0.10.1.md` - Step-by-step migration guide (500+ lines)
    - Breaking changes documentation
    - Pre-migration checklist
    - Detailed migration procedure
    - Post-migration verification steps
    - Rollback procedure
    - Common issues and solutions
- **Application Updates**:
  - Updated `fastapi_app.py` to use Scheduler V2 on startup
  - Removed all legacy scheduler references
  - Updated frontend routes for new scheduler pages

### Changed
- **Scheduler Architecture**: Complete replacement of thread-based scheduling with Celery Beat
- **API Endpoints**: Legacy `/api/scheduler/*` endpoints deprecated in favor of `/api/v2/scheduler/*`
- **Configuration**: Settings renamed and reorganized for Scheduler V2
  - `scheduler_enabled` → `scheduler_v2_enabled`
  - `scheduler_interval` → Per-schedule configuration
  - Added 20+ new configuration options

### Deprecated
- `/api/scheduler/start` - Use `/api/v2/scheduler/start`
- `/api/scheduler/stop` - Use `/api/v2/scheduler/stop`
- `/api/scheduler/status` - Use `/api/v2/scheduler/status`
- `/api/scheduler/trigger` - Use `/api/v2/scheduler/trigger/discovery`

### Removed
- `SchedulerService` (legacy thread-based scheduler)
- `EnhancedSchedulerService` (interim scheduler)
- Legacy scheduler API endpoints (`/api/scheduler/*`)
- Thread-based scheduling implementation

### Fixed
- **Reliability**: Eliminated race conditions in thread-based scheduler
- **Scalability**: Distributed task execution replaces single-threaded processing
- **Monitoring**: Complete visibility into job execution and failures
- **Recovery**: Automatic retry mechanism for failed operations

### Security
- **Authentication**: All Scheduler V2 API endpoints require authentication
- **Authorization**: Job actions restricted to authenticated users
- **Input Validation**: Pydantic models validate all API requests

### Migration Notes
- **Breaking Change**: Cannot rollback to legacy scheduler after upgrade
- **Database Migration**: Run `python migrations/019_add_scheduler_v2_tables.py`
- **Data Migration**: Run `python scripts/migrate_to_scheduler_v2.py`
- **Verification**: Run `python scripts/verify_scheduler_v2_migration.py`
- **Dependencies**: Requires Celery, Redis, and updated requirements.txt
- **Services**: Must start Celery workers and Beat scheduler
- See `docs/MIGRATION_0.10.1.md` for complete migration guide

## [0.10.0-beta.1] - 2024-12-01

### Added
- 🔒 **Security**: Fixed 10 critical vulnerabilities (issue #165)
- 🔧 **Installation Wizard**: Guided first-run setup (issue #163)
- 🎬 **Video Import System**: Reliable import with duplicate detection
- ✅ **API Validation**: Pre-configuration testing
- 📚 **Documentation**: Complete user guides (issue #91)
- 📊 **Performance Dashboard**: System monitoring (issue #95)
- 🔄 **Migration Tools**: Database upgrade utilities (issue #92)
- 🐳 **Unraid Support**: Official Unraid template (issue #97)

### Changed
- **Versioning**: Adopted SemVer 0.x conventions for pre-production

## [0.9.9] - 2024-11-04

### Changed
- Code cleanup and optimization
- Performance improvements

## Earlier Versions

Previous version history not documented. See GitHub releases for more information.

---

## Version Links

[Unreleased]: https://github.com/prefect421/mvidarr/compare/v0.12.3...HEAD
[0.12.3]: https://github.com/prefect421/mvidarr/compare/v0.12.2...v0.12.3
[0.12.2]: https://github.com/prefect421/mvidarr/compare/v0.12.1...v0.12.2
[0.12.1]: https://github.com/prefect421/mvidarr/compare/v0.12.0...v0.12.1
[0.12.0]: https://github.com/prefect421/mvidarr/compare/v0.11.9...v0.12.0
[0.11.9]: https://github.com/prefect421/mvidarr/compare/v0.11.8...v0.11.9
[0.11.8]: https://github.com/prefect421/mvidarr/compare/v0.11.7...v0.11.8
[0.11.7]: https://github.com/prefect421/mvidarr/compare/v0.10.1...v0.11.7
[0.10.1]: https://github.com/prefect421/mvidarr/releases/tag/v0.10.1
[0.10.0-beta.1]: https://github.com/prefect421/mvidarr/releases/tag/v0.10.0-beta.1
[0.9.9]: https://github.com/prefect421/mvidarr/releases/tag/v0.9.9
