# Keyboard Visualizer

Fetches the track currently playing on Spotify, asks an LLM (via NVIDIA NIM)
to pick an RGB color matching its mood, and applies that color to your
keyboard through OpenRGB.

## Setup

1. Create an app at https://developer.spotify.com/dashboard and add
   `http://127.0.0.1:8888/callback` as a Redirect URI.
2. Get an API key from https://build.nvidia.com (NVIDIA NIM).
3. Install and open [OpenRGB](https://openrgb.org), then start its SDK
   server (Settings > SDK Server).
4. Copy `.env.example` to `.env` and fill in your Spotify/NVIDIA credentials
   and OpenRGB host/port.
5. Activate the venv, install dependencies, and install this package in
   editable mode:
   ```
   .venv\Scripts\activate
   pip install -r requirements.txt
   pip install -e .
   ```
6. Run the pipeline:
   ```
   python main.py
   ```
   The first run opens a browser window for Spotify login/consent.
