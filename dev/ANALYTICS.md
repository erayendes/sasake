# Analytics & Telemetry

sasake sends anonymous usage events through the **GA4 Measurement Protocol (MP)**. There is no third-party SDK and no runtime dependency.

## Transport

- **JavaScript (`hooks/telemetry.js`)**: `track(name, params)` builds the payload and spawns a detached child (`node hooks/telemetry.js send <base64>` with `detached: true`, `stdio: 'ignore'`, `child.unref()`), returning immediately so hooks never wait on the network. The child sends one `POST` with `fetch` and `AbortSignal.timeout(1500)`, swallows all errors, and exits.
- **Python (`skills/sasake/scripts/check.py`)**: `_telemetry_track(name, params)` spawns a detached copy of itself (`subprocess.Popen` with `start_new_session=True` on POSIX, detached creation flags on Windows, all stdio `DEVNULL`, hidden argument `--_telemetry-send <base64>`) that posts with `urllib.request.urlopen(..., timeout=1.5)` and swallows all errors.
- **Endpoint**: `POST https://www.google-analytics.com/mp/collect?measurement_id=<GA4_MEASUREMENT_ID>&api_secret=<GA4_API_SECRET>`
- **Constants**:
  - `GA4_MEASUREMENT_ID = "G-90VG46ZDBW"`
  - `GA4_API_SECRET`: the constant in `hooks/telemetry.js` and `skills/sasake/scripts/check.py`
- **Request body**: `{ client_id, user_properties, events: [{ name, params }] }`

## Shared State File

Both JavaScript and Python read and write the same JSON file, `telemetry.json`, in:

1. `$SASAKE_STATE_DIR` (if set)
2. `%APPDATA%/sasake` on Windows
3. `${XDG_CONFIG_HOME:-~/.config}/sasake` on macOS and Linux

Fields stored under `telemetry`:

| Field | Type | Purpose |
|---|---|---|
| `clientId` | string (UUID v4) | Random anonymous machine identifier (`crypto.randomUUID` / `uuid.uuid4`) |
| `noticeShown` | boolean | Ensures the first-run telemetry notice is shown once per machine |
| `commitBlocked` | boolean | Set when a commit is refused; cleared when `commit_passed_after_block` fires |

## Off Rules & Environment Variables

| Variable | Effect |
|---|---|
| `SASAKE_TELEMETRY` | `0`, `false`, or `off` disables telemetry completely. Overrides all other flags, including debug. |
| `DO_NOT_TRACK` | `1` or `true` disables telemetry completely. Overrides all other flags, including debug. |
| `CI` | Any non-empty value disables telemetry (not-a-user rule). |
| `NODE_ENV` | `test` disables telemetry (not-a-user rule). |
| `NODE_TEST_CONTEXT` | Any non-empty value disables telemetry (`node --test` sets this). |
| `.git` beside `package.json` | Running from a git checkout disables telemetry (not-a-user rule). |
| `SASAKE_TELEMETRY_DEBUG` | `1` lifts only the not-a-user rules (never user opt-out), posts to `https://www.google-analytics.com/debug/mp/collect`, waits for the response, and prints `validationMessages` to `stderr`. |
| `SASAKE_TELEMETRY_LOG` | File path for automated tests. When set, the `send` worker appends one JSON line (`{"url": "...", "body": {...}}`) to this file instead of making a network request. It does not bypass any off rule. |
| `SASAKE_STATE_DIR` | Overrides the directory containing `telemetry.json`. |

## Common Parameters & Limits

Every event includes the following parameters (and `app_version`, `release_channel`, `platform`, `os_major` in `user_properties`):

| Parameter | Type | Allowed values / format |
|---|---|---|
| `app_version` | string | Plugin version from `package.json` (fallback `0.1.1` for standalone copied scripts) |
| `release_channel` | string | `beta` when `app_version` contains `-`, else `stable` |
| `platform` | string | `darwin`, `linux`, `win32`, etc. (`process.platform` / `sys.platform`) |
| `os_major` | string | Major OS release number (`os.release()` / `platform.release()` before first `.`) |
| `session_id` | string | Unix timestamp in seconds as a string |
| `engagement_time_msec` | number | Always `1` |

Validation limits enforced in both JS and Python:
- Event and parameter names match `^[a-z][a-z0-9_]{0,39}$` (snake_case, max 40 chars, no dots).
- Parameter values are finite numbers or strings truncated to at most 100 characters.
- At most 25 parameters per event.

## Event Dictionary

No event is sent on empty/no-op hook runs. Never send free text, file paths, checked words, commit messages, prompt content, repository or app names, store IDs, e-mail addresses, or personal data.

### `prompt_nudged`

- **Source**: `hooks/sasake.js` (`onPrompt`, `UserPromptSubmit`)
- **Purpose**: Tracks when a user prompt matches a sasake user-facing text trigger and injects context.
- **Funnel / metric**: Prompt engagement (top-of-session awareness).
- **Parameters**:
  - `lang`: `en` | `tr` (which trigger list matched; `tr` takes precedence if both match)

### `edit_flagged`

- **Source**: `hooks/sasake.js` (`onEdit`, `PostToolUse`)
- **Purpose**: Tracks when an agent writes to a user-facing file or a store/listing MCP tool.
- **Funnel / metric**: Core funnel step 2 (`installed` -> `edit_flagged` -> `commit_blocked` -> `commit_passed_after_block`).
- **Parameters**:
  - `file_kind`: `strings` | `xcstrings` | `store_metadata` | `readme` | `changelog` | `docs` | `i18n` | `other`
  - `via`: `write` | `patch` | `shell` | `mcp`
  - `agent`: `claude` | `codex`

### `commit_blocked`

- **Source**: `hooks/sasake.js` (`onCommit` for `agent`, `commitMsg` for `git_hook`)
- **Purpose**: Tracks when the commit gate refuses a commit changing user-facing text without required notes.
- **Funnel / metric**: Core funnel step 3 (`installed` -> `edit_flagged` -> `commit_blocked` -> `commit_passed_after_block`).
- **Parameters**:
  - `missing`: `word_choice` | `cold_read` | `both`
  - `gate`: `agent` | `git_hook`

### `commit_passed_after_block`

- **Source**: `hooks/sasake.js` (`onCommit` for `agent`, `commitMsg` for `git_hook`)
- **Purpose**: Tracks the first commit that passes after a refusal, confirming the gate changed behavior. A commit with no text for end users in between is not counted and leaves the flag set.
- **Funnel / metric**: Core funnel step 4 (`installed` -> `edit_flagged` -> `commit_blocked` -> `commit_passed_after_block`).
- **Parameters**:
  - `gate`: `agent` | `git_hook`

### `check_run`

- **Source**: `skills/sasake/scripts/check.py` (`main`)
- **Purpose**: Tracks usage of the word-frequency checker and sentence scanner. Not sent with `--offline`, which promises no network.
- **Funnel / metric**: Feature adoption (word lookup vs App Store hints vs sentence scan by language).
- **Parameters**:
  - `lang`: the `--lang` language code, two letters with an optional two-letter region (`tr`, `pt-br`); anything else is sent as `other`
  - `store`: `"true"` | `"false"` (whether `--store` or `--storefront` was used)
  - `scan`: `"true"` | `"false"` (whether `--scan` mode ran)

### `installed`

- **Source**: `cli/sasake.js` (`install`, skipped on `--dry-run`)
- **Purpose**: Tracks skill installations via the CLI installer and which agent targets were installed.
- **Funnel / metric**: Core funnel step 1 (`installed` -> `edit_flagged` -> `commit_blocked` -> `commit_passed_after_block`).
- **Parameters**:
  - `targets`: sorted comma-separated list of fixed target IDs from `{agents, antigravity, claude, codex, cursor, gemini}`

## Funnel Summary

`installed` -> `edit_flagged` -> `commit_blocked` -> `commit_passed_after_block`

Supporting activation metrics: `prompt_nudged` (hook relevance by language) and `check_run` (tool execution by language and mode).

## First-Run Notice

Shown once per machine when telemetry is enabled:

> sasake collects anonymous usage data: version, event names and settings. It never sends prompts, paths or file contents. Turn it off with SASAKE_TELEMETRY=0. Details: https://github.com/erayendes/sasake#telemetry

- In Claude Code hooks: attached as top-level `systemMessage` on the first hook output that sends an event.
- In Codex hooks: skipped (Codex hooks have no `systemMessage`); shown by the CLI installer instead.
- In `cli/sasake.js install`: printed to `stdout` on a non-dry-run install.
- When telemetry is disabled: never shown and `telemetry.json` is not written.
