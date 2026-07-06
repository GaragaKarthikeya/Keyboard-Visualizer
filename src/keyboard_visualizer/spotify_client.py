import os

import spotipy
from dotenv import load_dotenv
from spotipy.oauth2 import CacheFileHandler, SpotifyOAuth

# Only the scopes this app actually reads (least privilege).
SCOPES = "user-read-currently-playing user-read-playback-state"

# spotipy.Spotify retries 429/5xx with exponential backoff and honors
# Retry-After by default (retries=3, status_retries=3, backoff_factor=0.3) —
# no need to hand-roll that here.
CACHE_PATH = ".cache"


def get_client() -> spotipy.Spotify:
    load_dotenv()
    auth_manager = SpotifyOAuth(
        scope=SCOPES, cache_handler=CacheFileHandler(cache_path=CACHE_PATH)
    )
    return spotipy.Spotify(auth_manager=auth_manager)


def reauthenticate() -> spotipy.Spotify:
    """Drop the cached token and force a fresh login (use when the refresh
    token itself has expired or been revoked)."""
    if os.path.exists(CACHE_PATH):
        os.remove(CACHE_PATH)
    return get_client()


def get_current_track(sp: spotipy.Spotify) -> dict | None:
    """Returns {"name", "artists", "album"} for the currently playing track,
    or None if nothing is playing."""
    current = sp.current_user_playing_track()
    if current is None or current.get("item") is None:
        return None

    track = current["item"]
    return {
        "name": track["name"],
        "artists": [artist["name"] for artist in track["artists"]],
        "album": track["album"]["name"],
    }
