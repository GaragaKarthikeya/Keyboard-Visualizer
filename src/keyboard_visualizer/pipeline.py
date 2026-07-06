from keyboard_visualizer import llm_client, rgb_client, spotify_client


def run() -> None:
    sp = spotify_client.get_client()
    track = spotify_client.get_current_track(sp)
    if track is None:
        print("Nothing is playing right now.")
        return

    artists = ", ".join(track["artists"])
    print(f"Now playing: {track['name']} — {artists}")

    llm = llm_client.get_client()
    rgb = llm_client.pick_color(llm, track)
    print(f"Picked color: rgb{rgb}")

    rgb_device = rgb_client.get_client()
    rgb_client.apply_color(rgb_device, rgb)
    print("Applied to RGB devices.")


if __name__ == "__main__":
    run()
