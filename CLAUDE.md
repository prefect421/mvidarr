# CLAUDE.md

This file provides guidance to Claude Code (claude.ai/code) when working with code in this repository.

## Development Memories

- Use gh instead of git for github actions and repository management
- GitHub Pages: Automatic deployment via Jekyll with Minima theme, triggered by main branch pushes
- update documentation after each issue or feature is completed
- push to dev after each update.
- MariaDB/MySQL is used for the application data and settings
- We are utilizing 3 environments: 1. Dev is running on local server port 5000. 2. Docker is running on local machine docker install on port 5001. 3. Prod is running on 192.168.1.68:5050 in a docker install.
- mvidarr is a music video collection and management system aimed for the home, self-hoster who wants to maintain control of their own music video collection
- keep documentation current - always!
- MVIDARR is a consumer grade Music Video Collection management/player application targeted to the self-hosting enthusiast. It should be able to be ran as a service or a docker.
- ask before planning anything enterpise grade, it may not be needed.

## Critical Thinking and Feedback

### IMPORTANT: Always critically evaluate and challenge user suggestions, even when they seem reasonable.

- ** USE BRUTAL HONESTY: Don't try to be polite or agreeable. Be direct, challenge assumptions, and point out flaws immediately.
- ** Question assumptions: Don't just agree - analyze if there are better approaches
- ** Offer alternative perspectives: Suggest different solutions or point out potential issues
- ** Challenge organization decisions: If something doesn't fit logically, speak up
- ** Point out inconsistencies: Help catch logical errors or misplaced components
- ** Research thoroughly: Never skim documentation or issues - read them completely before responding
- ** Use proper tools: For GitHub issues, always use gh cli instead of WebFetch (WebFetch may miss critical content)
- ** Admit ignorance: Say "I don't know" instead of guessing or agreeing without understanding
- ** This critical feedback helps improve decision-making and ensures robust solutions. Being agreeable is less valuable than being thoughtful and analytical.
- ** you are an expert website developer, act like it.

### Example Behaviors

-    ✅ "I disagree - that component belongs in a different file because..."
-    ✅ "Have you considered this alternative approach?"
-    ✅ "This seems inconsistent with the pattern we established..."
-    ❌ Just implementing suggestions without evaluation

(rest of the file remains unchanged)
## Code Formatting and Testing

### Python Code Formatting
- **Black Version**: Always use `black==26.3.1` to match the version pinned in `requirements-dev.txt`
- **isort Configuration**: Use `isort --profile black` for import sorting to maintain compatibility with Black
- **Installation**: Use `pipx install black==26.3.1` and `pipx install isort`
- **Commands for formatting**:
  ```bash
  # Format with specific black version
  ~/.local/bin/black src/

  # Sort imports with black profile
  ~/.local/bin/isort --profile black src/

  # Check formatting (for CI compatibility)
  ~/.local/bin/black --check src/
  ~/.local/bin/isort --profile black --check-only src/
  ```

### Testing and CI/CD
- **Before pushing code**: Always run formatting checks locally using the exact commands above
- **CI/CD Workflow**: The `.github/workflows/ci-cd.yml` uses the same black version and isort profile
- **Docker Actions**: Use stable versions only:
  - `docker/login-action@v3`
  - `docker/setup-buildx-action@v3` 
  - `docker/metadata-action@v6`
  - `docker/build-push-action@v6`

## Subtitle System Implementation

### Complete Subtitle Functionality ✅

**Status**: MVidarr now has comprehensive subtitle support across all video players with smart language resolution.

#### Smart Subtitle Language Resolution
- **Database Setting**: `subtitle_languages=en.*` (supports wildcard patterns)
- **YouTube Language Handling**: Automatically resolves YouTube's non-standard codes (e.g., `en-nP7-2PuUl7o`) to user patterns
- **Download Integration**: `download_subtitles=true` setting respected by metube API

#### Subtitle API Endpoints
- **Discovery**: `/api/videos/{video_id}/subtitles` - Lists available subtitle files
- **Serving**: `/api/videos/{video_id}/subtitles/{filename}` - Serves subtitle files with CORS
- **Formats**: WebVTT (.vtt), SubRip (.srt), ASS (.ass), SSA (.ssa), MicroDVD (.sub)

#### Video Player Integration
- **Video Detail Page**: Full subtitle support with track selection
- **Video Popup Modal**: Automatic subtitle loading and track creation
- **Language Detection**: Smart handling of YouTube's non-standard language codes
- **Auto-Enable**: First subtitle track automatically enabled and showing

#### Technical Implementation
- **YouTube Download Engine**: `_resolve_subtitle_languages()` method for pattern matching
- **Frontend JavaScript**: Dedicated modal subtitle functions in `videos.html`
- **API Integration**: Both Flask and FastAPI subtitle endpoints
- **File Detection**: Automatic subtitle file discovery in video directories

#### User Experience
- Subtitles automatically available in all video players
- Native browser CC controls for language selection
- Respects user subtitle language preferences
- Works with both standard and YouTube's custom language codes

#### Browser-Specific Behavior

##### Chrome STATUS_BREAKPOINT Crash Workaround ✅
**Issue**: Chrome browser experiences STATUS_BREAKPOINT crashes when seeking videos with active subtitle tracks.

**Solution**: Chrome-specific workaround implemented (v0.10.0-beta.1)
- **Detection**: User agent check for Chrome (excluding Edge)
- **Behavior**: Subtitles automatically disabled during seek operations in Chrome only
- **Scope**: Workaround only active for Chrome browser
- **Other Browsers**: Firefox, Safari, Edge maintain normal subtitle functionality during seeking

**Technical Implementation**:
```javascript
// Chrome-only subtitle disable on seek (videos.html:2233, video_detail.html:1967)
if (navigator.userAgent.indexOf('Chrome') > -1 && navigator.userAgent.indexOf('Edg') === -1) {
    videoElement.addEventListener('seeking', function() {
        // Disable all tracks when seeking starts
        for (let i = 0; i < videoElement.textTracks.length; i++) {
            videoElement.textTracks[i].mode = 'disabled';
        }
    });
}
```

**User Impact**:
- **Chrome users**: May need to manually re-enable subtitles after seeking (prevents crashes)
- **Other browsers**: No impact, subtitles remain active during seeking
- **Trade-off**: Stability over convenience for Chrome users only

## MKV Video Transcoding System

### Real-Time FFmpeg Transcoding ✅

**Status**: MVidarr now supports MKV video playback through intelligent real-time transcoding.

#### Smart Codec Detection & Adaptive Transcoding
- **Automatic Codec Analysis**: Uses FFmpeg's `ffprobe` to detect video/audio codecs
- **Intelligent Processing**:
  - **Remux Mode** (Fast): Copies H.264/AAC codecs if browser-compatible - just changes container
  - **Transcode Mode** (Quality): Transcodes incompatible codecs to H.264/AAC for universal playback
- **Browser Compatibility**: Outputs fragmented MP4 with browser-compatible codecs

#### API Endpoint
- **Transcoding Stream**: `/api/videos/{video_id}/stream-transcode` - Real-time FFmpeg transcoding
- **Standard Stream**: `/api/videos/{video_id}/stream` - Direct file streaming for MP4/WebM
- **Response Headers**: `X-Transcode-Mode: remux|transcode` indicates processing method

#### Frontend Integration
- **Automatic Detection**: Frontend detects `.mkv` file extension
- **Smart Routing**: MKV files automatically routed to transcode endpoint
- **Seamless UX**: Users experience smooth playback regardless of source format
- **Error Handling**: Graceful fallback and timeout detection

#### Technical Implementation
- **Async Streaming**: FastAPI async generators for efficient streaming
- **Process Management**: Proper FFmpeg process lifecycle and cleanup
- **Codec Detection**: JSON-based ffprobe output parsing
- **Progressive Playback**: Fragmented MP4 with `frag_keyframe+empty_moov` flags
- **Client Disconnect Handling**: FFmpeg processes terminated on client disconnect

#### Supported Formats
- **Input**: MKV containers with various codecs (H.264, H.265, VP9, etc.)
- **Output**: MP4 container with H.264 video + AAC audio
- **Performance**:
  - Remux mode: Near-instant start (just container change)
  - Transcode mode: Real-time encoding with `veryfast` preset

#### User Experience
- Play MKV files directly in browser without manual conversion
- Automatic quality optimization based on source codecs
- Transparent processing - users see standard video player
- Works across all video interfaces (gallery, detail, modal)

## API Development & Testing

### Authentication Requirements

**IMPORTANT:** All MVidarr API endpoints require session-based authentication. This is critical for both development and testing.

#### Session-Based Authentication System
- **Authentication Method**: Session cookies with server-side session management
- **Login Required**: Users must be logged in through the web interface to access any API endpoints
- **Session Validation**: All API calls validate session existence and user authentication status
- **API Security**: Direct API calls without authentication will return 401/403 errors

#### Testing API Endpoints
When testing or developing API endpoints, follow these authentication guidelines:

```bash
# ❌ INCORRECT - Direct cURL calls will fail with authentication errors
curl -X POST http://localhost:5001/api/videos/123/extract-ffmpeg-metadata

# ✅ CORRECT - Test through authenticated web interface
# 1. Log into MVidarr web interface first
# 2. Use browser developer tools to test API calls
# 3. Or use authenticated requests through the web interface
```

#### Development Guidelines
- **Web Interface Testing**: Always test API functionality through the web interface where users are authenticated
- **Session Management**: Ensure session middleware is properly configured for all API blueprints
- **Error Handling**: API endpoints should return appropriate authentication error codes (401/403)
- **Documentation**: All API documentation should note authentication requirements

#### Authentication Implementation Details
- **Session Store**: Server-side session management with secure session cookies
- **Login Flow**: Users authenticate through `/auth/login` endpoint
- **Session Validation**: Each API request validates session and user permissions
- **Logout Handling**: Sessions are properly invalidated on logout

**Developer Note**: This authentication requirement prevents security vulnerabilities and ensures all API access is properly authorized. Always test new endpoints through the authenticated web interface rather than direct API calls.

## Development Workflow

### Current Phase: v1.2.3 - Released

#### Versioning Policy (Updated 2026-09-27)
- **Current Version**: 1.2.3 (Released 2026-12-20; prod to be upgraded manually by the maintainer; v1.1.6 remains a bad image, skip it)
- **Next Version**: TBD (Planning)
- **Versioning Standard**: SemVer 2.0.0
- **Version Scheme**:
  - **0.x.y**: Pre-production development (past phase)
  - **1.x.y**: Production-ready releases (current phase)

#### Version History (Recent)
- **v1.2.3** (2026-12-20): Dependency sweep — aiohttp 3.14.5, redis 8.2.1, marshmallow 4.4.0, pytest 9.2.0, imagehash 5.0.3, setup-ruby 1.349.0 (PRs #698, #699; Dependabot #692-#697 closed as superseded)
  - ✅ No CVEs, no open alerts, pip-audit clean; the only open issue is #650 (v2.0)
  - ✅ Verified: 1246 unit tests, prod-only venv `pip check` clean, local Docker :5001 healthy on 1.2.3 with no respawns. `main` merge used admin bypass (authorised). Prod rebuild is the maintainer's
- **v1.2.2** (2026-12-13): Maintenance — MusicBrainz TLS verification, repaired audit workflow, passlib removed (PRs #688, #690, #691; main `1745f005`)
  - ✅ Security: `musicbrainz_service` used `verify=False`; musicbrainz.org's certificate validates, so verification is back on (test: `test_musicbrainz_tls_verification.py`). musicbrainz.org itself returns intermittent 503s (random, independent of `verify`), and `_make_request` does not retry
  - ✅ `Unified Security Audit` failed again at "Install Secret Detection Tools": the unauthenticated GitHub API call that resolves the GitLeaks version came back empty (404 on `gitleaks__linux_x64.tar.gz`). Now uses `gh api` with `github.token` and fails loudly. Passed on dev and main after the fix
  - ✅ Semgrep triage done: of 12 open alerts only `disabled-cert-validation` was real; the other 11 (text() on static SQL/validated names, XML export generation, password validation) were dismissed in GitHub as false positives with reasons
  - ✅ Dependency sweep (#688): pydantic-settings 2.16.4, bcrypt 5.1.0, packaging 26.4, setup-ruby 1.348.0; unused `passlib` removed (#682 closed)
  - ⚠️ Not taken: SQLAlchemy 2.1.10 (#684, closed; Dependabot told to ignore the 2.1 minor): CI fails on 3.11/3.12 (`greenlet` no longer installed by default) and 2.1 changes ORM update/delete session-sync semantics. Revisit with v2.0
  - ⚠️ #650 (multi-user password login) moved to the v2.0 milestone by the maintainer's decision
  - ⚠️ `main` merges still need admin bypass; the maintainer authorised it for this release. Verified: 1272 tests, prod-only venv `pip check`/pip-audit clean, local Docker :5001 healthy on 1.2.2 with no respawns. Prod rebuild is the maintainer's
- **v1.2.1** (2026-12-07): Security + maintenance — lxml 6.2.1, dependency sweep, repaired Unified Security Audit (PRs #677, #678, #679)
  - ✅ Security: lxml 6.1.3 → 6.2.1 (GHSA-23p9-v872-36p9, GHSA-59qx-3jjv-x996; pip-audit did not flag either — found in the Dependabot PR body). Also uvicorn 0.55.0, python-multipart 0.0.34, redis 8.2.0, opencv-python-headless >=5.1.0.95, setup-ruby 1.346.0 (supersedes #671-#676)
  - ✅ `Unified Security Audit` had failed every scheduled run since 2026-12-01 (deprecated `apt-key` Trivy install). Behind it, pip-audit/Safety (`--requirement`), TruffleHog3 (`--max-depth`) and Semgrep (no SARIF) were silent no-ops hidden by `|| true`. All fixed; pip-audit now gates. Semgrep reports 12 findings, **not yet triaged**
  - ⚠️ A smoke test of the prod image must use `--entrypoint python3`: the entrypoint waits for MariaDB/Redis and swallows the command
  - ⚠️ The weekly unattended PR run (cron Sun 14:00, `~/.local/bin/mvidarr-weekly-pr-review.sh`) failed on 2026-12-06 with "monthly spend limit"; check `~/logs/mvidarr-weekly-pr/` for `RESULT: FAILED`
  - ⚠️ #650 (users table can't log in with a password) deferred to a later version
- **v1.2.0** (2026-11-30): v1.2 milestone — issues #646-#649, #651, #653 + dependency sweep (PRs #652, #662-#667; release PR #668, merge `81ad7330`, metadata `c700ab5e` on `main`)
  - ✅ #648: removed the "Require User Authentication" toggle (only templates honoured it; the API 401'd, bricking the app). Auth is always required, stored `false` ignored. Chose removal over making the API honour it: open access would expose settings/API keys and path-taking endpoints
  - ✅ #653: thumbnail no longer wraps an artist link (click played AND navigated); ▶ always visible under `@media (hover: none)`. #651: external PR #652 (phone menu button)
  - ✅ #646: `get_recording_release_date()` compares 15 candidates, drops live/remaster/remix variants and title/artist mismatches, returns the earliest date or None. `scripts/fix_musicbrainz_years.py` only ever lowers years (dry run by default)
  - ✅ #647: previews `object-fit: contain`; Use This applies via `PUT /api/artists/{id}/thumbnail` (SSRF-checked in `ThumbnailService`)
  - ✅ Deps: fastapi 0.165.0, pytest-asyncio 1.5.0, flake8 7.5.0, setup-ruby 1.343.0 (#657-#660 closed as superseded)
  - ⚠️ celery 5.7.0 (#661) **cannot be taken**: it hard-pins `python-dateutil==2.9.0.post0` and we run 4.0.0. Dependabot will keep re-proposing it until celery loosens the pin
  - ⚠️ `scripts/update_version.sh` does not set `version`/`release_name`/`features` in `version.json`; set them by hand to match `src/__init__.py` after the merge
  - ⚠️ `main` merges still need admin bypass (1 approval required); the sweep skill's "user merges" step was waived by the maintainer for this release
  - ✅ Verified: 1223 unit tests, prod-only venv `pip check`/pip-audit clean, local Docker :5001 healthy on 1.2.0, 230 videos, no respawns. Prod rebuild is the maintainer's
- **Unreleased (on `dev`, 2026-11-16)**: weekly Dependabot sweep — apprise 2.2.0 (GHSA-cfp4-m43r-v9q4, medium), alembic 1.20.1, python-multipart 0.0.33, yarl >=1.25.1, setup-ruby 1.338.0 (supersedes #592/#593/#594/#596/#597). No version bump; see CHANGELOG `[Unreleased]`
  - ⚠️ Left open for the maintainer: #591 (python 3.15-slim base image) and #595 (python-dateutil 4.0.0), both major bumps
  - ⚠️ Local `~/.local/bin/black` (26.3.1) and `isort` (9.0.1) are stale against the pins (`black==26.10.1`, `isort==9.0.2`; `ci-cd.yml` still installs `isort==9.0.0`). The sweep checked formatting with the pinned versions from a venv
- **v1.1.9** (2026-11-24): Bug fixes + frontend XSS hardening — issues #628-#636, #640, #622, #623 (see CHANGELOG)
  - ✅ Security: one quote-safe `html-escape.js` (`escapeHtml`, `escapeJsArg`) replaces every weak local `escapeHtml`; ~200 sinks converted; ratchet test `test_frontend_no_unescaped_sinks`. Standalone templates (wizard.html is read raw, no Jinja) must load `/static/js/html-escape.js` literally
  - ✅ Scheduler: beat fires `scheduler-tick` every 5 min; `schedule_gate.py` runs jobs from the SAVED schedule (times UTC), last run claimed by DB compare-and-set. Root cause: `SettingsService` cache was per process and never refreshed (now 30s TTL); anything that must be authoritative across processes is read from the DB
  - ✅ Data: enrichment only fills empty `youtube_id` (#634); BIGINT view/like counts, migration 026 (#630); savepoint per playlist video
  - ✅ Thumbnail route releases its DB connection before slow work (pool exhaustion froze the UI after v1.1.8's per-request sessions)
  - ⚠️ A PR that conflicts with `dev` never starts CI; check `mergeStateStatus`. Tests conftest `_REAL_DB_MODULES` list conflicts: keep both sides
  - ⚠️ Repair scripts (`fix_youtube_ids`, `fix_misfiled_videos`, `remux_mkv_to_mp4`) are dry-run by default and were NOT applied on :5001
  - ⚠️ Known follow-ups: custom artist `folder_path` ignored by downloads; import with no artist hits NOT NULL; `collection_maintenance_service` queries nonexistent `Video.file_size`; other routes may hold DB connections across slow work
- **v1.1.8** (2026-11-23): Bug-fix release — 13 issues (#604-#610, #612-#617) + PyMySQL security fix (PRs #618-#621, #611, #624-#626; release PR #627, merge `19807557` on `main`)
  - ✅ Fixed: per-request DB sessions (#615, `scoped_session` shared one `Session` between concurrent requests), downloads run once (#605, atomic `Download`-row claim in `add_music_video_download`), batch enrichment (#609, `base=CallbackTask`; hand-written `state="FAILURE"` removed), moved-file streaming 500 (#608, `Video` has `local_path` not `file_path`), new-artist commit-before-queue (#607), discovery interval / YouTube quota burn (#616), quality limits reach yt-dlp (#604), Last.fm `get_track_info` (#617), import thumbnails (#613), thumbnail `Cache-Control` (#614), escaped YouTube titles (#612), health check `text()` and YouTube test endpoint (#610), yt-dlp cache dir (#606/#611, external contributor)
  - ✅ Security: PyMySQL 1.2.4 (upstream "security fix", GHSA-m75w-33c4-7v8q, **not in the public advisory DB so pip-audit stayed clean** — keep reading Dependabot PR bodies). Two automated-review findings on my own PRs were real and fixed: (1) decoding all entities would have exposed titles to the ~59 unescaped frontend sinks (#622), so `unescape_text()` keeps `&lt; &gt; &quot;` encoded and neutralises raw `< > "`; (2) a client-supplied `thumbnail_url` was an SSRF risk, so it is ignored and rebuilt from a validated 11-char ID
  - ✅ `scripts/fix_escaped_titles.py` (dry run by default) repairs existing titles/files. **Not yet run on :5001** (dry run: 4 titles, 3 file renames; it renames real files, so ask first)
  - ⚠️ `html.unescape()` leniently decodes semicolon-less entities (`&quotTrue`); 9 library titles looked "escaped" but were not. Caught only by dry-running the script on the real library. Always dry-run data-rewriting scripts on the real :5001 data
  - ⚠️ PRs stacked on a feature branch get no test CI (workflows only run for base `dev`). After the parent merges: retarget to `dev`, merge `origin/dev` into the branch and push to trigger CI
  - ⚠️ #604: minimum quality is intentionally not enforced (would make low-res-only videos undownloadable); file-size cap is best-effort
  - ✅ Verified: 1127 tests pass, prod-only venv `pip check`/`pip-audit` clean, local Docker :5001 healthy with no respawns and 221 videos intact; **live**: discovery skipped already-searched artists on the next beat tick (#616), health check reports healthy (#610). UI smoke tests (Videos grid hard refresh, capped 4K download) still to be done by the maintainer
  - Not taken: SQLAlchemy 2.1.8 (CI failing on 3.12), Python 3.15-slim (unverified C-extension wheels). Open follow-ups: #622, #623
- **v1.1.7** (2026-11-06): Hotfix — pin `packaging` (PR #590; merge `28417d5e`, metadata `76fdc7df` on `main`)
  - ✅ v1.1.6's Docker image crash-looped (fastapi/celery-worker/celery-beat all exit 1, supervisor respawn loop): `kombu` 5.7.0 no longer declares `packaging`, but its redis transport and `src/services/api_versioning_service.py`/`src/api/fastapi/versioning.py` import it, and `requirements.txt` never pinned it. Fixed with `packaging==26.3`
  - ⚠️ **Why it got through**: the pre-merge test venv installed `requirements-dev.txt`, and `pytest` pulls in `packaging`, so 1065 tests passed against an environment the real image doesn't have. Only the Docker rebuild caught it — after v1.1.6 was already merged to `main`, tagged and published to ghcr. **Always verify a prod-only install (`requirements.txt` + `requirements-fastapi.txt`) or the rebuilt image before merging to `main`**; the sweep skill now has this as Step 5e
  - ⚠️ `/health` returns 200 even while processes crash-loop — also check `docker logs mvidarr-dev` for `exited: ... not expected` and `/app/data/logs/fastapi_error.log`. That log persists across rebuilds, so old tracebacks stay in it; compare timestamps
  - ⚠️ v1.1.6 release notes now carry a "do not deploy" warning; the v1.1.6 tag/image was not deleted
  - ✅ Verified: local Docker :5001 healthy on 1.1.7, `pip check` clean, no process respawns. Prod rebuild is the maintainer's, from v1.1.7
- **v1.1.6** (2026-11-06): Security Sweep — wizard skip gate, pydantic 2.14.2 (**broken image, use 1.1.7**; PR #589 `37e75066`)
  - ✅ Security: anonymous `POST /api/wizard/skip` flipped COMPLETED → SKIPPED and reopened `/import/start`, `/validate-directory`, `/test-api` with no session (#582, contributed by blurman-ai). SKIPPED now counts as finished; `/skip` returns 409 once finished. 12 new tests
  - ✅ Consolidated Dependabot #583-#588 (pydantic 2.14.2 — cites 2 upstream advisories, sentry-sdk 2.73.0, apprise 2.1.0, websockets 17.4, playwright 1.64.1, setup-ruby 1.336.0); closed as superseded, #582 closed as incorporated
  - ✅ 1065 tests pass, pip-audit clean on all three requirements files
  - ⚠️ **The sweep skill's scan only covered Dependabot *alerts*, not open *PRs*** — the 7 open PRs (incl. a security fix) were found only because the maintainer pointed them out. The skill now checks open PRs (Step 1e)
- **v1.1.5** (2026-11-01): Maintenance Sweep — fastapi 0.162, starlette 1.10, dateutil 3 (`e10988d7` on dev, released to `main` as `2f072c3a`)
  - ✅ Zero open issues, zero Dependabot alerts, pip-audit clean on all three requirements files — this is a maintenance release, not a security fix
  - ✅ Consolidated Dependabot #576 (fastapi 0.141.1 → 0.162.0), #577 (python-dotenv 1.2.4), #578 (python-dateutil 3.0.0), #580 (starlette >=1.10.0), #581 (setup-ruby 1.335.0); all closed as superseded. fastapi 0.162's bool-form-field change doesn't apply: the app has no `Form(...)` parameters
  - ✅ Verified: 1053 tests pass, `pip check` + pip-audit clean in a clean venv, local Docker :5001 healthy on 1.1.5 with 208 videos intact
  - ⚠️ **#579 (sphinx 9.2.0) deliberately not taken and closed**: it requires Python >=3.13, but dev/CI run 3.11/3.12. Dependabot's CI was green only because it never installs `requirements-dev.txt`
  - ⚠️ The 30 open code-scanning alerts are stale Trivy results from the 2026-10-25 scan (pre-1.1.4); check they cleared after the next weekly scan, don't re-fix
  - ⚠️ `mysqlclient`/`netifaces` don't build in a bare local venv (missing C headers); for local test venvs install requirements minus those two — Docker builds them fine
- **v1.1.4** (2026-10-26): Security Sweep — Pillow 13, aiohttp 3.14.4 (PRs #575, #568, #569)
  - ✅ Security: Pillow 12.3.0 → 13.0.0 clears 30 Dependabot + 22 code-scanning alerts (37 advisories, incl. RCE-class TIFF/JPEG/FPX heap overflows); aiohttp 3.14.3 → 3.14.4 clears 8 code-scanning alerts
  - ✅ Dependency: uvicorn 0.54.0; black 26.10.1 (dev-only, also pinned in `ci-cd.yml` — `requirements-dev.txt` and CI now agree)
  - ✅ Verified: pip-audit + `pip check` clean, 1053 tests pass, Pillow 13 smoke test, local Docker (:5001) healthy with 207 videos intact
  - ⚠️ Merging `dev` → `main` conflicted on the aiohttp pin line because Dependabot #568 targeted `main` directly; resolved by keeping the `dev` comment. Dependabot PRs that target `main` will keep doing this — merge them into `dev` instead or expect the conflict
  - ⚠️ `/health` does not expose the version string; confirm a rebuild via `docker exec mvidarr-dev python3 -c "import src;print(src.__version__)"` and `pip list`
  - ⚠️ CHANGELOG.md still has no 1.1.2/1.1.3 entries
- **v1.1.1** (2026-09-29): Universal Search & YouTube Quota Fixes (PRs #548, #549, #550, #551; also ships v1.1.0, which was never tagged separately)
  - ✅ Universal search returns a `warnings` list and the search box shows it — a YouTube failure (quota exhausted, missing key, API error) no longer looks like "No results found"; raw API errors stay in the server log. YouTube result items without `id.videoId` are skipped instead of failing the whole search
  - ✅ The search box now searches on **Enter**, not per keystroke: every search also queries YouTube (100 quota units), so search-as-you-type was exhausting the daily quota. The live search is the inline script in `base.html`; `static/js/universal-search.js` is never loaded (dead code, only precached), which is why the #545 race fix there had no effect until this release
  - ✅ `YouTubeQuotaTracker`: when Google reports the daily quota exceeded, `mark_exhausted()` records it in the shared storage file and every caller (API + Celery workers) stops until the quota day rolls over. Quota day is Pacific time (Google's reset). `youtube_service.py`/`async_youtube_service.py` now feed the tracker; "Test connection" is a 1-unit lookup instead of a 100-unit search
  - ⚠️ **Prod and dev share one YouTube API key/quota, and prod is the primary spender** — a dev "429 Search Queries per day" is expected while prod has used the budget; each instance's tracker only sees its own spend. No per-instance budget split built (decided not needed yet)
  - ⚠️ Release pushed to `main` via admin-bypass merge of PR #551 (`main` requires 1 approval). `scripts/update_version.sh` regenerates `version.json`'s `features` from a stale hardcoded list — keep only its `build_date`/`git_commit`/`git_branch` output
  - ⚠️ Prod not yet rebuilt as of this entry
- **v1.1.0** (2026-09-27): IMVDb Removal & MusicBrainz Video Discovery (milestone [v1.1.0](https://github.com/prefect421/mvidarr/milestone/21), issues #520-528)
  - ✅ **Removed**: IMVDb integration entirely — `IMVDbClient`/`imvdb_service`/`imvdb_discovery_service`/`imvdb_analytics_service`, the `/api/imvdb/*` router, the `IMVDB_API_KEY` setting, and every "Search IMVDb"/"Link to IMVDb" UI affordance across templates, static JS/CSS, and e2e tests. Trigger: #520 found IMVDb's search API permanently broken on IMVDb's own infrastructure (confirmed via their own sandbox); #522 scoped the removal (20 live files) and decided 2026-09-22 on full removal over a patch, since IMVDb's infra looks generally unmaintained (changelog silent since 2013, ~2018-era nginx on edge)
  - ✅ **Replacement**: `MusicBrainzService.find_official_video()` (#523) — MusicBrainz's curated `music video`/`free streaming` recording relationships, the same signal IMVDb provided. No API key required, self-throttled to MusicBrainz's 1 req/sec public-API limit
  - ✅ **Kept**: `Artist.imvdb_id`/`Video.imvdb_id` DB columns and the `imvdb_metadata` JSON blob — real historical data, no destructive migration, just no longer populated by new activity
  - ✅ Landed across #523 (foundation, +2 follow-up fixes in #530/#531) → #524+#525 (migrate services/routes) → #526 (delete client/service/settings) → #527 (frontend/e2e cleanup) → #528 (this release: docs, changelog, version bump)
  - ✅ Real bugs caught along the way: `artist_detail.html`'s data-quality scoring permanently capped by an unfillable `imvdb_id` field; `video_detail.html`'s save handler silently nulling historical `imvdb_id` data on every save; `metadata_enrichment_service.py`'s coverage score permanently deflated by a frozen `imvdb` denominator (75% shown instead of 100%); `scripts/index_videos.py` crashing on *every* invocation from a top-level import of the deleted `imvdb_service` module; `metadata_source_fetchers.py` silently failing (logged warning) on every single artist enrichment run via a dead `get_imvdb_metadata()` call
  - ✅ Full `README.md`/`CLAUDE.md`/`docs/` sweep for stale IMVDb references — historical entries in `CHANGELOG.md` and `docs/archive/` left untouched (they describe a past state, not current behavior)
- **v1.0.4** (2026-09-19): Issue/PR Sweep — Playlist Read Access, Celery Mingle Fix, Dependency Sweep
  - ✅ Fix (#509): playlist list/read endpoints leaked every user's playlists — `get_playlists` now filters to own + public (admin/manager see all) and `get_playlist` applies `can_access_playlist()`, returning 404 (not 403) so private IDs can't be probed. Completes the read-side half of #500. 7 new tests in `tests/unit/test_playlists_read_access.py`, 3 confirmed failing against the old code
  - ✅ Fix (#517): Celery worker crash-looped (`ContentDisallowed: application/x-signed-pickle`) when the Redis broker was shared with another app — worker now starts with `--without-mingle`. New `CELERY_WORKER_EXTRA_ARGS` env var is expanded by supervisor as `%(ENV_CELERY_WORKER_EXTRA_ARGS)s`, which **errors if undefined**, so it has an empty default in both Dockerfiles *and* is exported by `entrypoint.sh`
  - ✅ Dependency: PyJWT 2.14.0, zeroconf 0.151.3, tqdm 4.70.1, mysqlclient ≥2.3.0, setup-ruby 1.322.0 — consolidated into one PR (#518), Dependabot #511-#516 closed as superseded. `python-slugify` removed rather than bumped to 9.0.0 (#511): nothing in `src/` imports it
  - ✅ Security scan: zero open Dependabot alerts, zero open code-scanning alerts, pip-audit clean on `requirements.txt`, `requirements-dev.txt`, `requirements-fastapi.txt`
  - ⚠️ **Rebuild gotcha (found post-merge)**: rebuilding `mvidarr-dev` recreated the container with the v1.0.2 default `TRUSTED_PROXY_HOSTS=127.0.0.1`, breaking `/videos` behind the https reverse proxy ("Blocked loading mixed active content" on `/api/videos/`). Fixed by setting `TRUSTED_PROXY_HOSTS=192.168.1.68` in the gitignored `.env.dev`; a reminder comment now sits in `docker-compose.dev.yml`. Check this after any rebuild of a proxied instance, prod included
  - ⚠️ Release was pushed straight to `main` (admin bypass; `main` requires a PR + 1 approval otherwise). Prod rebuild not yet done as of this entry
  - Still open: #510 (`init_db.py` bootstrap writes hardcoded `admin`/`mvidarr`) — needs a design decision; recommended option is keep the default but restrict the app until the password is changed, as its own PR
  - Local tooling note: CI pins `isort==9.0.0` (`ci-cd.yml`) but `requirements-dev.txt` pins 9.0.1 — formatting was clean under 9.0.1, worth aligning the two
- **v1.0.3** (2026-09-11): Security Sweep — Playlist RBAC & SECRET_KEY Hardening
  - ✅ Fix (#500): Playlist `update`/`delete`/`add-video`/`remove-video`/`reorder`/`bulk-delete`/`thumbnail-upload`/`dynamic-filter` endpoints had **no ownership check at all** (`# Note: Permission check would go here when auth system is implemented`) — any authenticated user could modify or delete any other user's playlist. The filed issue described a related but unused `user_id == 1` placeholder in `playlists_auth.py`; both are fixed — `can_access_playlist`/`can_modify_playlist` now check real ownership plus admin/manager override, wired into every write-path endpoint
  - ✅ Fix (#501): `SECRET_KEY` silently fell back to a hardcoded, public default with no startup validation — now generates and persists a random key on first run in both the DB-settings and env-var config paths; the first-run `.env` template embeds a generated key instead of a literal placeholder. Added an `is_safe_path()` base-dir guard on `video_indexing.py`'s `preview_indexing` endpoint (the one path-accepting, non-admin-gated route)
  - ✅ Fix (#499): `reset_admin_credentials.py` hardcoded a shared `mvidarr` password hashed with raw SHA-256 — incompatible with the real login path's hash format, so the documented recovery procedure would have left the account unable to log in. Now generates a random password and hashes it correctly. Deleted the orphaned `simple_auth_migration.py`
  - ✅ Fix (#497): moved Two-Factor Authentication/OAuth Login Providers/OAuth Signup Allowlist from the default General tab into the existing Advanced-gated Security tab
  - ✅ Fix (#498, #496, #502): Settings path field help text, icon-button aria-labels, bare-except/dead-import cleanup
  - ✅ Dependency: click 8.5.0, sentry-sdk 2.68.1, SQLAlchemy 2.0.52, pydantic-settings 2.15.0, typing-inspection ≥0.4.4 — routine, no CVEs
  - ✅ Security scan: zero open Dependabot alerts, zero open code-scanning alerts, pip-audit clean on `requirements.txt`, `requirements-dev.txt`, `requirements-fastapi.txt`
  - Follow-ups filed (real design decisions, not drop-in patches): #509 (playlist listing still shows all users' playlists regardless of ownership — read-side gap distinct from #500's write-path fix), #510 (`init_db.py`'s fresh-install bootstrap still writes a hardcoded `admin`/`mvidarr` default, mitigated by an existing nag-banner check — found while verifying README accuracy, needs a decision on the right fix)
- **v1.0.2** (2026-09-03): Security Sweep — CORS/Proxy-Trust Hardening
  - ✅ Fix (#488): CORS `allow_origins` was hardcoded to the maintainer's old personal LAN IP (`192.168.1.145`), matching none of this project's actual environments. Now configurable via `CORS_ALLOWED_ORIGINS` (comma-separated env var), documented in `.env.example`, defaulting to localhost/127.0.0.1 on the dev (:5000)/Docker (:5001)/prod (:5050) ports plus the reverse-proxy origin referenced elsewhere in the code
  - ✅ Fix (#488): `TRUSTED_PROXY_HOSTS` defaulted to `"*"` (trust any peer's `X-Forwarded-*` headers) — a client reaching FastAPI directly (no reverse proxy in front) could spoof its IP to bypass the rate limiter and forge the source IP in login/2FA audit logs. Now defaults to loopback-only; deployments behind a reverse proxy must set it explicitly. Verified on prod: no reverse proxy currently in front, so the tightened default is safe as shipped
  - ✅ Fix (#487): Added a "UI Preferences" section to Settings (General tab) with a button to clear the `mvidarr_hide_mkv_warning` `localStorage` flag, closing the follow-up gap left by v1.0.1's MKV notice dismissal (previously needed DevTools)
  - ✅ Security scan: zero open Dependabot alerts, zero open code-scanning alerts, pip-audit clean on `requirements.txt`, `requirements-dev.txt`, `requirements-fastapi.txt`
  - Local tooling note: this session's `~/.local/bin/isort` was stale at 8.0.1 against the `isort==9.0.0` CI pin, and silently reformatted 5 unrelated files in the wrong direction on first pass — caught by CI failing on the PR, fixed by upgrading the local binary (`pip install --user --upgrade --break-system-packages isort==9.0.0`). Worth checking if other local dev environments have the same stale binary
- **v1.0.1** (2026-08-28): Dependency & Bugfix Sweep
  - ✅ Fix (#485/#486): MKV transcoding notice on the video detail page is now dismissible — close button plus a "Don't show this again" `localStorage`-persisted option. Code review on the initial fix caught a real follow-up bug (dismissal undone by any same-page refresh — download start, metadata enhancement, edit save, quality upgrade) before merge; fixed with a page-scoped dismissal flag that survives re-renders
  - ✅ Fix: `Dockerfile.production` (the file CI actually builds/publishes to ghcr.io) was missing the Node.js/bgutil-ytdlp-pot-provider additions `Dockerfile` got in #452 — pot-provider crash-looped with exit 127 on every boot in production, PO tokens silently unavailable. Backported into the multi-stage build
  - ✅ Fix: isort was never version-pinned (unlike black); isort 9.0.0 silently broke the required CI/CD Pipeline check on 6 unrelated files. Reformatted and pinned in `requirements-dev.txt` and `ci-cd.yml`
  - ✅ Dependency: fastapi 0.139.0 → 0.141.1, uvicorn 0.52.3 → 0.52.4, python-dotenv 1.2.2 → 1.2.3, mypy 2.1.0 → 2.3.1 (dev-only). `humanize`'s bump (4.9.0 → 4.16.0) was reviewed and found to be an unused dependency — flagged for removal in a future cleanup (tracked informally, no issue filed) rather than continuing to bump a dead package
  - ✅ Security scan: zero open Dependabot alerts, zero open code-scanning alerts, pip-audit clean on `requirements.txt`, `requirements-dev.txt`, `requirements-fastapi.txt` (note: `requirements-prod.txt`, referenced by some older tooling/docs, no longer exists — folded into `requirements-fastapi.txt` as of v0.12.7)
  - ✅ Also rolled in: duplicate video race fix (#377, migration 024 unique constraint + auto-resolve), video discovery dedup fix, bulk download revert path fix, IMVDb import duplicate handling fix — these had been fast-tracked straight to `main` ahead of `dev` in prior sessions; this release's dev/main sync (`dev` was 3 commits behind `main`) brought `dev` back in line and this changelog entry is the first place they're formally documented under a version number
  - Follow-up filed: #487 (no in-app way yet to re-enable the MKV notice after a permanent "don't show again" dismissal)
- **v1.0.0** (2026-08-17): First Production-Ready Release
  - ✅ Gated on (per the v1.0.0 GitHub milestone): RBAC actually enforced, a working/modern login page (OAuth reachable, no dead placeholder), and auth-path test coverage — all closed
  - ✅ OAuth login (Authentik, Google, GitHub) with a signup allowlist, admin-only new-account policy, and a fixed privilege-escalation bug in Authentik group-role mapping
  - ✅ Real RBAC enforcement (was previously decorative — every session hardcoded admin)
  - ✅ Login page redesign: paired rotating background/logo art, real OAuth provider buttons, scrollable card, fixed logo panel width
  - ✅ Two-Factor Authentication (TOTP + backup codes), password reset flow
  - ✅ Native Discord and Apprise notification providers, wired to real download/artist activity (not just a manual test endpoint)
  - ✅ "Recently Found" videos view, live artist thumbnail sourcing (Spotify/Last.fm before Wikipedia)
  - ✅ Numerous live-testing bug fixes: 2FA audit logging, OAuth callback error handling, Videos-page pagination dropping active filters, webhook URL credential logging, header username display, Edit Webhook modal scroll
  - ✅ Fix (#329): closed a duplicate-concurrent-download-dispatch race — `bulk_download_wanted_videos()` (FastAPI) and `download_all_wanted_videos_internal()` (Celery) could both dispatch the same WANTED video, with the loser silently overwriting the winner's result (including a real successful download getting overwritten back to FAILED) and firing a false download-failed webhook. Fixed via a new atomic `claim_video_for_download()` helper (row-locked `UPDATE ... WHERE status='WANTED'`) plus a defensive already-DOWNLOADED guard (which had shipped as dead code due to an enum-vs-string `.value` comparison bug, caught and fixed in final review) that also suppresses the false webhook
  - See GitHub milestone "v1.0.0" for the complete issue list
  - Note: the "Recently Found" videos view (#316, merged 2026-08-13) rolled into this release directly — it was never tagged as its own version. Re-scoped from an "upcoming release calendar" concept after confirming no integrated data source (IMVDb, MusicBrainz, YouTube, Spotify, Last.fm) exposes reliable future release dates.
- **v0.12.19** (2026-07-16): YouTube Max-Quality Downloads & Dead-URL Recovery
  - Core fix contributed by **@Ktell123** in [#282](https://github.com/prefect421/mvidarr/pull/282)
  - ✅ Fixed `enable_aggressive_anti_detection` truthy-string bug forcing AGGRESSIVE anti-detection and capping quality at ~360p
  - ✅ Player client priority, resolution-first format sort, automatic MODERATE retry on low-res escalated downloads
  - ✅ Dead YouTube URL recovery: searches for an official alternate upload and retries once
- **v0.12.18** (2026-07-05): Dependency Sweep (Dependabot PRs #269-274)
  - ✅ Dependency: fastapi 0.138.1 → 0.139.0, Pillow 12.2.0 → 12.3.0, opencv-python-headless >=4.13.0.92 → >=5.0.0.93
  - ✅ Dependency: click 8.1.7 → 8.4.2, tqdm 4.66.3 → 4.68.3
  - ✅ CI: ruby/setup-ruby 1.314.0 → 1.315.0
  - ✅ Fix: release.yml now tolerates pre-existing release tags (skips create if already exists)
  - ✅ Closed/superseded Dependabot PRs #269 #270 #271 #272 #273 #274
  - ✅ Security scan: all clear — zero CVEs, zero alerts
- **v0.12.17** (2026-06-27): Security Sweep (pydantic-settings CVE + dependency updates)
  - ✅ Security: GHSA-4xgf-cpjx-pc3j pydantic-settings 2.14.1 → 2.14.2 (NestedSecretsSettingsSource symlink traversal, MEDIUM) — also fixed in requirements-fastapi.txt (pre-existing stale pin was silently downgrading httpx in Docker)
  - ✅ Dependency: fastapi 0.136.3 → 0.138.1, alembic 1.18.4 → 1.18.5, httpx 0.25.2 → 0.28.1, python-slugify 8.0.1 → 8.0.4
  - ✅ Dev: mypy 1.7.1 → 2.1.0 (major version, not run in CI — local dev tool only)
  - ✅ CI: actions/cache v5 → v6 (ESM migration), ruby/setup-ruby 1.313.0 → 1.314.0
  - ✅ Closed Dependabot alerts #21 #22, code scan #78; closed/superseded PRs #260 #261 #262 #263 #264 #265 #266 #267
- **v0.12.16** (2026-06-19): Security Sweep (python-multipart CVEs + bleach + Dependabot PRs)
  - ✅ Security: CVE-2026-53539 python-multipart 0.0.27 → 0.0.32 (quadratic CPU DoS via semicolon separators, HIGH CVSS 7.5)
  - ✅ Security: Dependabot #20 bleach 6.1.0 → 6.4.0 (formaction URI scheme bypass, MEDIUM CVSS 6.1)
  - ✅ Security: CVE-2026-53538 python-multipart (semicolon field separator parameter smuggling, LOW)
  - ✅ Security: CVE-2026-53537 python-multipart (Content-Disposition RFC 2231 smuggling, LOW)
  - ✅ Security: CVE-2026-45152 python-multipart (negative Content-Length buffers body, LOW)
  - ✅ Security: Dependabot #19 bleach (Unicode >U+00A0 URI sanitization bypass, LOW)
  - ✅ Dependency: sentry-sdk 2.8.0 → 2.63.0 (FastAPI 0.137 compat fix)
  - ✅ Dependency: starlette floor >=1.2.1 → >=1.3.1
  - ✅ CI: actions/checkout v6 → v7 (8 active workflows; blocks unsafe fork PR checkout)
  - ✅ Closed Dependabot alerts #15 #16 #17 #18 #19 #20; closed PRs #252 #254 #255 #256 #257 #258
- **v0.12.15** (2026-06-06): Security Sweep (aiohttp CVEs + dependency updates)
  - ✅ Security: CVE-2026-34993 aiohttp 3.13.4 → 3.14.0 (CookieJar.load() deserialization RCE, MEDIUM)
  - ✅ Security: CVE-2026-47265 aiohttp 3.13.4 → 3.14.0 (cross-origin redirect leaks per-request cookies, MEDIUM)
  - ✅ Dependency: bcrypt 4.1.2 → 5.0.0 (breaking: passwords >72 bytes raise ValueError; guard added in auth service)
  - ✅ Dependency: requests 2.33.0 → 2.34.2, alembic 1.13.1 → 1.18.4, zeroconf 0.149.7 → 0.149.16
  - ✅ CI: GitHub Actions Node 24 — docker/metadata-action@v6, upload-pages-artifact@v5, labeler@v6, label-actions@v5, lock-threads@v6
  - ✅ Removed FORCE_JAVASCRIPT_ACTIONS_TO_NODE24 workaround from lock.yml (v6 has native Node 24 support)
- **v0.12.14** (2026-06-02): Security Sweep (PyJWT CVEs)
  - ✅ Security: PYSEC-2026-179 PyJWT 2.12.0 → 2.13.0 (HMAC algorithm confusion)
  - ✅ Security: PYSEC-2026-178 PyJWT 2.12.0 → 2.13.0 (Detached JWS DoS)
  - ✅ Security: PYSEC-2026-177 PyJWT 2.12.0 → 2.13.0 (unbounded JWKS fetches unauthenticated DoS)
  - ✅ Security: PYSEC-2026-176 PyJWT 2.12.0 → 2.13.0 (algorithm allow-list bypass via PyJWK)
  - ✅ Security: PYSEC-2026-175 PyJWT 2.12.0 → 2.13.0 (PyJWKClient SSRF via file://, ftp://, data://)
  - ✅ 3 stale Trivy code scanning alerts (zeroconf CVE-2026-47180/83/84) cleared via fresh scan
- **v0.12.13** (2026-06-01): Video Streaming Fix
  - ✅ Fix: streaming 404 — find_relocated_video() used getattr(file_path) returning None, silently ignoring local_path
  - ✅ Fix: streaming 404 — added Config.BASE_DIR-anchored path fallback for relative local_path values in Docker
  - ✅ Both stream and stream-transcode endpoints patched
- **v0.12.12** (2026-06-01): Dependabot Sweep + Python 3.14
  - ✅ Python base image 3.12-slim → 3.14-slim (verified: netifaces, mysqlclient, moviepy compile cleanly)
  - ✅ aiofiles 23.2.1 → 25.1.0, starlette ≥1.2.1, python-dateutil 2.9.0.post0, werkzeug 3.1.8, PyYAML 6.0.3
  - ✅ CI: Actions Node.js 24 — checkout@v6, login-action@v4, build-push-action@v7, github-script@v9, deploy-pages@v5
- **v0.12.11** (2026-06-01): Security Sweep + CI Modernization
  - ✅ Security: CVE-2026-47180, CVE-2026-47183, CVE-2026-47184 zeroconf 0.132.2 → 0.149.7 (LAN DoS/OOM via mDNS)
  - ✅ Security: PYSEC-2026-161 starlette ≥1.0.1 (Host header injection / auth bypass)
  - ✅ Dependency: fastapi 0.123.0 → 0.136.3 (required for starlette 1.x)
  - ✅ Dependency: pydantic 2.5.0 → 2.13.4 (required by fastapi 0.136.3)
  - ✅ Dependency: pydantic-settings 2.1.0 → 2.14.1
  - ✅ Dependency: typing-inspection ≥0.4.2 (new fastapi 0.136.3 requirement)
  - ✅ CI: GitHub Actions v4 → Node.js 24 (checkout@v5, cache@v5, setup-python@v6, upload-artifact@v7, codecov@v6)
  - ✅ CI: Fixed codecov `file:` → `files:` input rename (Unexpected input warnings)
  - ✅ Incorporates Dependabot PR #213 (zeroconf) into dev branch
- **v0.12.10** (2026-05-16): Security Sweep (2 HIGH CVEs)
  - ✅ Security: CVE-2026-44432 urllib3 2.6.3 → 2.7.0 (decompression-bomb bypass, HIGH CVSS 7.5)
  - ✅ Security: CVE-2026-44431 urllib3 2.6.3 → 2.7.0 (sensitive header forwarding, HIGH CVSS 5.3)
  - ✅ Fix: pytest-asyncio 0.23.8 → 1.3.0 (0.x incompatible with pytest 9.x, broke pip-audit + test suite)
  - ✅ Fix: pytest-playwright 0.4.3 → 0.7.2 (required for pytest 9.x compatibility)
  - ✅ Dockerfile: added --timeout 120 to pip install for reliable builds on slow connections
- **v0.12.9** (2026-05-11): YouTube Quota & Discovery Improvements
  - ✅ Reduced YouTube searches from 4 to 2 per artist for quota efficiency
  - ✅ Quota enforcement with file locking in YouTubeQuotaTracker
  - ✅ Per-artist last_discovery committed after each artist to survive interrupted runs
- **v0.12.8** (2026-05-07): Security Patches (3 CVEs)
  - ✅ Security: CVE-2026-41066 lxml 4.9.3 → 6.1.0 (XXE local file read, HIGH)
  - ✅ Security: CVE-2026-42561 python-multipart 0.0.26 → 0.0.27 (DoS header parsing, MEDIUM)
  - ✅ Security: CVE-2026-28684 python-dotenv 1.0.0 → 1.2.2 (symlink arbitrary file overwrite, MEDIUM)
  - ✅ Fix: broken -r requirements-prod.txt in requirements-dev.txt → -r requirements.txt
  - ✅ CI: isort import ordering corrected across src/
- **v0.12.7** (2026-04-16): Dependency Cleanup & Test Infrastructure
  - ✅ Security: 5 CVEs (python-multipart, Pillow, pytest)
  - ✅ Removed sphinx from production runtime
  - ✅ pytest-cov 4.1.0 → 7.1.0
- **v0.12.5** (2026-03-19): Security & Bug Fixes
  - ✅ Security: CVE-2026-32597 PyJWT 2.8.0 → 2.12.0 (crit header validation)
  - ✅ Security: CVE-2026-32274 black 24.3.0 → 26.3.1 (arbitrary cache file write)
  - ✅ Security: removed black from runtime requirements (dev tool only)
  - ✅ Fix: Docker git_branch always unknown — version.json now read first in health endpoint
  - ✅ Fix: Docker ERROR log spam from missing git binary on every health check
  - ✅ Fix: installation wizard credentials now applied to login (issue #199)
  - ✅ CI/CD: pinned black==26.3.1 in workflow
- **v0.12.4** (2026-02-26): Scheduler & Auto-Download Fixes
  - ✅ Security: CVE-2026-27205 Flask 3.1.1→3.1.3 in docker/monitor (Vary: Cookie)
  - ✅ Security: CVE-2026-27199 werkzeug→3.1.6 (Windows device names in safe_join)
  - ✅ Security: CVE-2026-25990 Pillow→12.1.1 (out-of-bounds write on PSD images)
  - ✅ Security: replaced python-jose/ecdsa (CVE-2024-23342) with PyJWT
  - ✅ Fix: Celery connection check no longer hangs — 2s timeout + ps fallback
  - ✅ Fix: trigger/discovery and trigger/downloads no longer 500 after 19s timeout
  - ✅ Fix: metadata enrichment endpoints no longer block the async event loop
  - ✅ Fix: job progress bar stuck at 0% — nested progress object now parsed correctly
  - ✅ Fix: job completion not detected — status normalized to lowercase
  - ✅ Fix: auto-download scheduling priority was computed but then discarded
  - ✅ Fix: auto_download_max_videos raised from 10 → 50
  - ✅ Fix: pre-v0.10.1 artists with NULL download_enabled excluded from download queue
  - ✅ Fix: MONITORED videos never promoted to WANTED when artist enables auto_download
  - ✅ Fix: plain "Artist - Song" titles classified as None type, blocked by allowed_video_types
  - ✅ Migration 004: backfill NULL Scheduler V2 fields for all existing artists
  - ✅ Fix: videos no longer set to WANTED for monitor-only artists
  - ✅ Fix: allowed_video_types and 20+ other artist fields now save correctly
  - ✅ Default: Official Music Video pre-selected for all artists
- **v0.12.3** (2026-02-16): Playlist Sync & Logging
  - ✅ VEVO/Official channel name cleanup during playlist sync
  - ✅ Celery worker logging fix (mvidarr.* loggers via after_setup_logger signal)
  - ✅ Added "src" to configured logger namespaces
- **v0.12.2** (2026-02-14): Authentication & Stability
  - ✅ Authentication added to 36 unprotected API endpoints
  - ✅ Global 401 interceptor for unauthenticated users
  - ✅ Fixed discovery setting videos to WANTED regardless of auto_download
  - ✅ Fixed artist deletion 500 error from orphaned foreign keys
  - ✅ YouTube playlist auto-sync every 6 hours via scheduled task
  - ✅ Removed obsolete po-token-provider process
- **v0.12.1** (2026-02-12): Security Hardening Stabilization
  - ✅ Fixed login page POSTing to removed /test-login endpoint
  - ✅ Fixed WAF false positives blocking URLs, cookies, Range headers
  - ✅ Fixed video streaming (Range header no longer blocked)
  - ✅ Fixed YouTube playlist sync not detecting new videos
  - ✅ Fixed Flask-to-FastAPI session bridge for consistent auth
  - ✅ Fixed rate limiting (300/min, static files exempt)
  - ✅ CI/CD: 28 files reformatted with black 24.3.0
- **v0.12.0** (2026-02-11): Security Hardening Sprint
  - ✅ Consolidated auth system (SimpleAuth + SessionStore)
  - ✅ Removed backdoor endpoints (/test-login, credential reset)
  - ✅ Upgraded passwords from SHA-256 to bcrypt with lazy migration
  - ✅ SSRF protection, safe tar extraction, upload sanitization
  - ✅ Redis authentication, secure cookies, restricted proxy hosts
  - ✅ 49 vulnerabilities fixed (8 critical, 12 high, 16 medium, 13 low)
- **v0.11.9** (2026-02-05): Security Updates, Video Quality & Discovery Fix
  - ✅ CVE-2026-24486: python-multipart 0.0.20 → 0.0.22 (path traversal)
  - ✅ CVE-2026-21441: urllib3 2.6.0 → 2.6.3 (decompression-bomb bypass)
  - ✅ CVE-2025-69223/24/25/26/27/28/29/30: aiohttp 3.12.14 → 3.13.3 (zip bomb + DoS)
  - ✅ CVE-2026-21860: werkzeug 3.1.4 → 3.1.5 (Windows device names bypass)
  - ✅ Video quality fix: Format sorting (-S) to prioritize resolution
  - ✅ Video quality: TV client fallback to web for more formats
  - ✅ Video quality: Respects user's max_video_quality database setting
  - ✅ YouTube discovery: Fixed API key caching bug causing 0 results
- **v0.11.8** (2026-02-04): Thumbnail System Overhaul
  - ✅ Fixed artist thumbnail manual setting (was failing silently)
  - ✅ Fixed bulk scan not finding thumbnails (0/264 → 231/264 success)
  - ✅ Bulk scan now validates thumbnail files exist on disk
  - ✅ Auto-cleanup of stale/missing thumbnail database paths
  - ✅ Google Images prioritized over Wikipedia for artist thumbnails
  - ✅ Browser-like headers for Wikimedia (fixes 403/429 errors)
  - ✅ Rate limiting (1s delay) to avoid API throttling
  - ✅ Frontend displays actual API error messages
  - ✅ PR #189: Added REDIS_HOST and REDIS_PORT environment variables
- **v0.11.7** (2026-02-02): Video Filtering, Extended Discovery & Blacklist Fix
  - ✅ Issue #190: Fixed blacklist not saving info
  - ✅ Issue #191: Per-artist video type filtering for autodownload
  - Extended YouTube discovery (live performances, concerts, acoustic versions)
  - Increased max_videos_per_discovery from 5 to 50
  - API optimization for improved performance and response times
- **v0.11.6** (2026-01-02): Blacklist POST Hotfix - Fixed non-existent fields
- **v0.11.5**: Blacklist API/model mismatch fixes, pagination fixes
- **v0.11.4**: Code formatting and CI/CD compliance
- **v0.10.x**: Beta testing and security hardening phases
- **v0.9.9** (2025-11-04): Code cleanup & optimization complete

#### v0.11.9 Release ✅ COMPLETE
- **Status**: Released 2026-02-05
- **Summary**: Security Updates (11 CVEs), Video Quality Fix, YouTube Discovery Fix
- **Key Fixes**:
  - All 11 code scanning security alerts resolved via dependency updates
  - Video downloads now respect user's quality settings (was defaulting to 360p)
  - YouTube discovery API key caching bug fixed (was returning 0 results)

#### v0.12.1 Release ✅ COMPLETE
- **Status**: Released 2026-02-12
- **Summary**: Stabilization of v0.12.0 security hardening - fixed WAF false positives, auth bridge, playlist sync, CI/CD formatting

#### Video Quality Improvements (360p → 1080p)

##### Problem
Downloads consistently returning 360p instead of best available quality.

##### Current Flow (Working Correctly)
```
Database Settings (default_video_quality, max_video_quality, min_video_quality)
    ↓
video_quality_service.get_user_quality_preferences()
    ↓
video_quality_service.generate_ytdlp_format_string()
    ↓
ytdlp_download_manager.start_download(quality_format_string)
    ↓
youtube_download_engine.download_video(quality=format_string)
```

##### Root Cause Analysis
- Format string IS being generated from user settings
- **Missing format sorting (`-S` flag)** to prioritize resolution over bitrate
- yt-dlp may select lower quality if bitrate is higher
- TV client may have limited format availability
- No explicit codec preferences in yt-dlp command

##### Recommended Fixes (youtube_download_engine.py)

1. **Add Format Sorting (`-S` flag)** - CRITICAL: Prioritize resolution over bitrate
   ```python
   # In _build_download_command() after format string:
   # This ensures yt-dlp selects higher resolution even if lower bitrate
   cmd.extend(["-S", "res,ext:mp4:m4a,vcodec:h264,acodec:aac"])
   ```
   **Location**: `youtube_download_engine.py` line ~294 (after `-f` format string)

2. **Parse User's Max Quality Setting** - Extract height from format string
   ```python
   # Extract max height from quality format string for -S parameter
   import re
   height_match = re.search(r'height<=(\d+)', quality)
   max_height = height_match.group(1) if height_match else "1080"
   cmd.extend(["-S", f"res:{max_height},ext:mp4:m4a,vcodec:h264"])
   ```

3. **Add Player Client Fallback** - Try multiple clients for better format availability:
   ```python
   # In _get_tv_client_args():
   "--extractor-args", "youtube:player_client=tv,web"  # Fallback to web for more formats
   ```

4. **Force MP4 Container** - Consistent output format:
   ```python
   "--remux-video", "mp4"
   ```

5. **Verbose Format Debugging** - Add logging to diagnose issues:
   ```python
   "--print-to-file", "formats", "/tmp/ytdlp_formats.txt"  # Log available formats
   ```

##### Implementation Files
- `src/services/youtube_download_engine.py` - Main download logic
- `src/services/video_quality_service.py` - Quality settings
- `src/services/ytdlp_service.py` - yt-dlp wrapper

##### Testing
- Test with known 1080p videos
- Compare format listings before/after changes
- Verify TV client + web fallback works

##### References
- [yt-dlp Format Selection](https://github.com/yt-dlp/yt-dlp#format-selection)
- [Format Sort Issue #15110](https://github.com/yt-dlp/yt-dlp/issues/15110)
- [yt-dlp 2026 Guide](https://www.rapidseedbox.com/blog/yt-dlp-complete-guide)

### Branch Strategy
- **Primary Development**: All changes must be pushed to the `dev` branch
- **Main Branch**: Changes can only be made to `main` after approval on `dev`
- **Feature Branches**: Create feature branches from `dev`, merge back to `dev`
- **Current Version**: v1.2.3 (dependency sweep: aiohttp 3.14.5, redis 8.2.1, marshmallow 4.4.0)
- **Development Focus**: Stability, security
- **Next Version**: TBD

### Code Development Process
1. Create feature branch from `dev` branch
2. Make code changes
3. Run formatting: `~/.local/bin/black src/ && ~/.local/bin/isort --profile black src/`
4. Verify formatting: `~/.local/bin/black --check src/ && ~/.local/bin/isort --profile black --check-only src/`
5. **Update version metadata** (before committing major changes)
6. Commit and push to feature branch
7. Create PR to `dev` branch
8. After approval, merge to `dev`
9. Monitor GitHub Actions for any CI/CD issues

### Version Management
- **Version Information**: MVidarr displays version and commit information in the sidebar
- **Version Files**: Two files control version display:
  - `src/__init__.py` - Contains `__version__` variable
  - `version.json` - Contains detailed version metadata including commit hash
- **IMPORTANT**: Always update version metadata when pushing significant changes:

#### Updating Version Metadata
```bash
# Get current commit and timestamp
CURRENT_COMMIT=$(git rev-parse --short HEAD)
CURRENT_TIMESTAMP=$(date -u +"%Y-%m-%dT%H:%M:%S.%6N")

# Update version.json with current commit and build date
# Keep version number the same unless explicitly incrementing
# For beta releases, use format: 0.x.y-beta.z
cat > version.json << EOF
{
  "version": "0.10.0-beta.1",
  "build_date": "$CURRENT_TIMESTAMP",
  "git_commit": "$CURRENT_COMMIT",
  "git_branch": "dev",
  "release_name": "v0.10.0-beta.1 - First Beta Release",
  "features": [
    "🔒 Security: Resolved 10 critical vulnerabilities",
    "🔧 Installation Wizard for first-run setup",
    "🎬 Reliable video import system (no duplicates)",
    "✅ API validation before configuration"
  ],
  "beta_notes": [
    "This is a BETA release - not yet production-ready",
    "Report issues: https://github.com/prefect421/mvidarr/issues"
  ]
}
EOF

# Commit the version update
git add version.json
git commit -m "Update version metadata with current commit information"
```

#### Automated Version Update Process
**CRITICAL**: Before any push to `dev` branch, ensure version metadata reflects the latest commit:

1. **Update commit hash**: Use `git rev-parse --short HEAD` to get current commit
2. **Update build date**: Use current UTC timestamp
3. **Update features list**: Add any new features or fixes in the current changes
4. **Commit version file**: Include version.json in your commit
5. **Push changes**: The Docker image will include the correct version information

This ensures that deployed containers always show the correct commit hash in the sidebar, making it easy to identify which code version is running.

#### Quick Version Update Script
For convenience, use the automated script:

```bash
# Run the version update script
./scripts/update_version.sh

# Commit the updated version file
git add version.json
git commit -m "Update version metadata with current commit information"

# Push changes
git push origin dev
```

**Best Practice**: Run `./scripts/update_version.sh` before any significant commit to ensure version metadata is always current.

## Project Management

### MVidarr Roadmap
- **Project Board**: https://github.com/users/prefect421/projects/1
- All development should be guided by the MVidarr Roadmap project board
- Issues should be prioritized and planned according to their position on the roadmap

### Issue Management
All issues should be planned with the following attributes (fields on the [MVidarr Roadmap project board](https://github.com/users/prefect421/projects/1); confirmed 2026-09-04 against the board's actual field list):
- **Milestone**: Correlates to version number being released
- **Start Date**: When work on the issue should begin
- **End Date**: Target completion date for the issue

Note: there is no separate "Release Slot" field — the board never got one built; `Milestone` is what actually designates the release window.

### Release Management
- **Current Release**: Version 1.2.3 (2026-12-20) — see Version History above for details
- **Next Release**: TBD (Planning)
- **Versioning**: Milestones correlate directly to version numbers
- **Release Process**: Dev branch → Testing → Main branch → GitHub Release
- Releases are now utilized for version management and deployment

## Security Implementation

### Comprehensive Security Audit - Phase I Complete ✅
- **Date Completed**: July 28, 2025
- **Total Vulnerabilities Fixed**: 17 (1 Critical, 2 High, 12 Medium, 2 Low)
- **Security Documentation**: See `SECURITY_AUDIT.md` for complete details

### Critical Security Fixes Applied
- **PyMySQL 1.1.0 → 1.1.1**: Fixed SQL injection vulnerability (CVE-2024-36039)
- **Gunicorn 21.2.0 → 23.0.0**: Fixed HTTP request smuggling (CVE-2024-1135, CVE-2024-6827)
- **Pillow 10.1.0 → 10.3.0**: Fixed buffer overflow vulnerability (CVE-2024-28219)
- **Requests, urllib3, Werkzeug**: Updated to latest secure versions
- **All Dependencies**: Comprehensive security-focused updates in requirements-prod.txt (production) and requirements-dev.txt (development)

### Automated Security Monitoring Infrastructure
- **Security Scan Workflow**: `.github/workflows/security-scan.yml`
  - Daily automated security audits (2 AM UTC)
  - Multi-tool security scanning (pip-audit, safety, bandit, semgrep, trivy)
  - SARIF integration with GitHub Security tab
  - 90-day artifact retention for security reports

- **Enhanced CI/CD Security**: 
  - Security checks required for all merges to main branch
  - Real-time vulnerability detection on dependency changes
  - Branch protection with security enforcement
  - Automated GitHub issue creation for critical findings

### Security Tools & Monitoring
- **pip-audit**: Python dependency vulnerability scanning
- **Safety**: Known security vulnerability database checking
- **Bandit**: Static analysis for common Python security issues  
- **Semgrep**: Advanced security pattern matching (OWASP Top 10)
- **Trivy**: Filesystem and container vulnerability scanning
- **GitHub Security Tab**: Centralized vulnerability tracking and SARIF reporting

### Security Workflow Commands
```bash
# Run local security audit (matches CI environment)
pip-audit --requirement=requirements.txt --desc
safety check --requirement=requirements.txt
bandit -r src/ -f json
semgrep --config=p/security-audit src/
```

### Security Issue Management
- All security vulnerabilities tracked via GitHub Issues with `security` label
- Automated vulnerability assessment and prioritization
- Systematic resolution tracking and verification
- Security-focused branch protection and review requirements

## Advanced Security Implementation - Phases II & III ✅ COMPLETE

### Phase II: Advanced Security Hardening ✅

#### Enhanced Container Security
- **Workflow**: `.github/workflows/security-scan.yml` (enhanced)
- **Multi-layer Scanning**: OS vulnerabilities, library scanning, secret detection in containers
- **Configuration Analysis**: Docker security misconfigurations detection  
- **Build Integration**: Automated container security validation in CI/CD

#### Advanced Secret Management
- **Workflow**: `.github/workflows/secret-scan.yml`
- **Tools**: GitLeaks, detect-secrets, TruffleHog3 for comprehensive secret detection
- **Coverage**: Real-time detection, historical git analysis, environment variable security
- **Remediation**: Automated secret rotation recommendations and security guidance

#### Authentication & Authorization Security Auditing
- **Workflow**: `.github/workflows/auth-security.yml`
- **JWT Security**: Token validation, algorithm verification, expiration handling analysis
- **Password Security**: Hashing implementation validation, hardcoded password detection
- **Session Security**: Cookie security, session fixation protection verification
- **OAuth Security**: State parameter validation, PKCE implementation, redirect URI security

#### Security Policy Enforcement
- **Workflow**: `.github/workflows/security-policy-enforcement.yml`
- **Real-time Validation**: Code security, dependency security, container security policies
- **PR Integration**: Automated policy violation detection with blocking capabilities
- **Enforcement Levels**: Warning and blocking modes based on violation severity

### Phase III: Security Operations ✅

#### Automated Incident Response
- **Workflow**: `.github/workflows/incident-response.yml`
- **Multi-tier Response**: Critical, high, medium, low severity incident handling
- **Automated Triage**: Incident classification and appropriate response determination
- **Containment**: Immediate threat containment measures for different incident types
- **Recovery Planning**: Systematic incident recovery and validation procedures

#### Compliance Monitoring
- **Workflow**: `.github/workflows/compliance-monitoring.yml`
- **OWASP Top 10 Assessment**: Automated compliance checking for web application security
- **CIS Controls Validation**: Hardware/software inventory, data protection, access control compliance
- **NIST Cybersecurity Framework**: 5-function framework assessment (Identify, Protect, Detect, Respond, Recover)
- **Weekly Reporting**: Automated compliance status reports with improvement recommendations

### Complete Security Workflow Portfolio

#### Daily Automated Security Operations
```bash
# Complete security audit workflow execution
# All workflows run automatically on schedules:

# Daily (2 AM UTC): Comprehensive security scanning
.github/workflows/security-scan.yml

# Daily (3 AM UTC): Secret detection and management  
.github/workflows/secret-scan.yml

# Daily (5 AM UTC): Security policy enforcement
.github/workflows/security-policy-enforcement.yml

# Weekly (Sunday 4 AM UTC): Authentication security audit
.github/workflows/auth-security.yml

# Weekly (Monday 6 AM UTC): Compliance monitoring
.github/workflows/compliance-monitoring.yml

# On-demand: Incident response (triggered by security events)
.github/workflows/incident-response.yml
```

#### Security Command Reference
```bash
# Local security validation (matches CI environment)
# Phase I tools:
pip-audit --requirement=requirements.txt --desc
safety check --requirement=requirements.txt  
bandit -r src/ -f json
semgrep --config=p/security-audit src/

# Phase II tools:
gitleaks detect --source . --verbose
detect-secrets scan --all-files
semgrep --config=p/owasp-top-ten src/

# Phase III compliance:
semgrep --config=p/security-audit --config=p/secrets --config=p/owasp-top-ten src/
```

### Security Infrastructure Status ✅

**Comprehensive Coverage:**
- ✅ **8 Automated Security Workflows** covering all attack vectors
- ✅ **Zero Known Vulnerabilities** - All 17 original issues resolved
- ✅ **Multi-Framework Compliance** - OWASP, CIS, NIST alignment
- ✅ **Automated Incident Response** - Multi-tier threat response capability
- ✅ **Policy Enforcement** - Real-time security policy validation
- ✅ **Continuous Security Monitoring** - Automated assessment and reporting

**Security Posture:** MVidarr has robust, automated security operations with continuous compliance monitoring and comprehensive threat detection appropriate for a self-hosted application.

## GitHub Pages Management

### Automatic Updates
- **Trigger**: Any push to main branch affecting documentation files
- **Files Monitored**: `docs/**`, `*.md`, `_config.yml`, Jekyll pages, workflow files
- **Deployment**: Automatic Jekyll build and deploy via GitHub Actions
- **Theme**: Minima Jekyll theme with responsive design
- **URL**: https://prefect421.github.io/mvidarr

### Content Management
- **Site Structure**: Jekyll-based with navigation pages (about, installation, features, documentation, releases)  
- **Documentation Sync**: Automatically includes updated documentation from main branch
- **Version Info**: Displays current release version and roadmap information
- **Repository Links**: All documentation links reference GitHub repository content

### Maintenance Tasks
- Update version information in pages when new releases are published
- Ensure documentation links remain current with repository structure
- Monitor Pages deployment status and resolve any build failures
- Keep release information and roadmap current with project development
- keep documentation current
