import os

from dotenv import load_dotenv
from openrgb import OpenRGBClient
from openrgb.utils import RGBColor

DEFAULT_HOST = "127.0.0.1"
DEFAULT_PORT = 1337


def get_client() -> OpenRGBClient:
    load_dotenv()
    host = os.environ.get("OPENRGB_HOST", DEFAULT_HOST)
    port = int(os.environ.get("OPENRGB_PORT", DEFAULT_PORT))
    try:
        return OpenRGBClient(address=host, port=port, name="keyboard-visualizer")
    except (ConnectionRefusedError, OSError) as exc:
        raise RuntimeError(
            f"Couldn't reach OpenRGB SDK server at {host}:{port}. "
            "Open the OpenRGB app and start the SDK server (Settings > SDK Server)."
        ) from exc


def apply_color(client: OpenRGBClient, rgb: tuple[int, int, int]) -> None:
    color = RGBColor(*rgb)
    for device in client.devices:
        device.set_color(color)
