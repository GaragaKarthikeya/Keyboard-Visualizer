import os
import re

from dotenv import load_dotenv
from openai import OpenAI

BASE_URL = "https://integrate.api.nvidia.com/v1"
MODEL = "meta/llama-4-maverick-17b-128e-instruct"

HEX_RE = re.compile(r"#?([0-9a-fA-F]{6})")

PROMPT_TEMPLATE = """A song is currently playing:
Title: {name}
Artist(s): {artists}
Album: {album}

Pick a single RGB color that best captures this song's sonic texture and mood
(e.g. warm/cool, energetic/calm, bright/dark).

Reply with ONLY a 6-digit hex color code (e.g. #3B82F6). No other text."""


def get_client() -> OpenAI:
    load_dotenv()
    api_key = os.environ.get("NVIDIA_API_KEY")
    if not api_key:
        raise RuntimeError("NVIDIA_API_KEY is not set — check your .env file.")
    return OpenAI(base_url=BASE_URL, api_key=api_key)


def pick_color(client: OpenAI, track: dict) -> tuple[int, int, int]:
    prompt = PROMPT_TEMPLATE.format(
        name=track["name"],
        artists=", ".join(track["artists"]),
        album=track["album"],
    )
    completion = client.chat.completions.create(
        model=MODEL,
        messages=[{"role": "user", "content": prompt}],
    )
    reply = completion.choices[0].message.content or ""

    match = HEX_RE.search(reply)
    if not match:
        raise ValueError(f"Couldn't parse a hex color from LLM reply: {reply!r}")

    hex_code = match.group(1)
    r = int(hex_code[0:2], 16)
    g = int(hex_code[2:4], 16)
    b = int(hex_code[4:6], 16)
    return (r, g, b)
