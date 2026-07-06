# CLAUDE.md

This file provides guidance to Claude Code (claude.ai/code) when working with code in this repository.

## Project status

Past the exploration phase — this is now the real app. Linear pipeline:
fetch the currently playing Spotify track -> prompt an LLM (NVIDIA NIM) to
pick an RGB color matching the song's texture/mood -> apply that color via
OpenRGB. Single-shot for now (`main.py` runs once and exits); polling/loop
mode, error recovery between stages, and a real UI are all still open.

## Commands

```
.venv\Scripts\activate               # activate the virtualenv
pip install -r requirements.txt      # install/update dependencies
pip install -e .                     # (re-run if pyproject.toml packaging config changes)
python main.py                       # run the full pipeline once
black .                              # format (also runs automatically in VS Code on save)
```

Requires the OpenRGB desktop app running with its SDK server started
(Settings > SDK Server) — `rgb_client.py` connects to it over a socket, it's
not just a pip dependency.

No test suite yet — the pipeline is thin orchestration over three external
APIs with no business logic of its own to verify. Add pytest once real logic
(e.g. color-mapping heuristics, polling/state handling) exists.

## Architecture

`src/keyboard_visualizer/` (editable-installed via `pip install -e .`, so it
imports as `keyboard_visualizer` from anywhere):

- `spotify_client.py` — `get_client()` builds an authenticated
  `spotipy.Spotify` via `SpotifyOAuth` (credentials read implicitly from env
  by spotipy itself, loaded from `.env`). `get_current_track()` returns a
  plain `{"name", "artists", "album"}` dict or `None`. `reauthenticate()`
  clears the token cache when the refresh token itself has expired/revoked.
- `llm_client.py` — `get_client()` builds an `openai.OpenAI` client pointed at
  NVIDIA's NIM endpoint using `NVIDIA_API_KEY`. `pick_color()` sends the track
  info in a prompt that asks for *only* a 6-digit hex code back, then parses
  it into an `(r, g, b)` tuple — raises `ValueError` if the reply doesn't
  contain a parseable hex code (LLM output isn't guaranteed structured).
- `rgb_client.py` — `get_client()` builds an `OpenRGBClient` connected to the
  local SDK server (`OPENRGB_HOST`/`OPENRGB_PORT`, default `127.0.0.1:1337`
  — note this differs from OpenRGB's documented default of 6742, so don't
  "fix" it back). `apply_color()` sets every connected device to one color.
- `pipeline.py` — `run()` wires the three together in sequence; this is the
  one place that knows the full flow. `main.py` at the repo root just calls it.

## Conventions

- `snake_case` for files, functions, variables; `PascalCase` for classes;
  `UPPER_SNAKE_CASE` for constants.
- Formatting is enforced by black (config in `pyproject.toml`, line length 88).

## Spotify Web API rules

Source of truth is the OpenAPI spec, not training data — endpoints and fields
change (e.g. `audio-features` was deprecated for new apps in late 2024). A
snapshot is vendored at `docs/spotify-openapi.yaml` (fetched 2026-07-07) for
offline reference — re-fetch from the URL below if it looks stale relative to
what the live API returns:
https://developer.spotify.com/reference/web-api/open-api-schema.yaml

- Don't guess endpoint paths or field names — check the spec above first.
- Auth: Authorization Code (with client secret, since this runs as a local
  script holding the secret) or Authorization Code with PKCE for anything
  client-side/public. Never Implicit Grant (deprecated). Client Credentials
  only for non-user-specific data.
- Redirect URIs must be HTTPS, except `http://127.0.0.1` for local dev. Never
  `localhost` or wildcards.
- Request only the scopes actually needed for the feature being built.
- Prefer current endpoints over deprecated ones (e.g.
  `/playlists/{id}/items` not `/playlists/{id}/tracks`, `/me/library` not the
  type-specific library endpoints).
- Not yet implemented here, needed before this becomes a long-running app:
  429 handling with exponential backoff honoring `Retry-After`, and
  refresh-token-expiry handling (re-prompt the user through auth again).
