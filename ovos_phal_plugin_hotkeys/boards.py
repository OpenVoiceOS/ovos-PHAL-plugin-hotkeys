"""Built-in button mappings per board."""

KEY_MICMUTE = 248
SW_MUTE_DEVICE = 14

BOARDS = {
    "mark2": {
        "key_down": {
            "ovos.mic.listen": 582,
            "mycroft.volume.increase": 115,
            "mycroft.volume.decrease": 114,
            # the VocalFusionDriver overlays report the mute switch as a key
            "mycroft.mic.mute": KEY_MICMUTE,
        },
        "key_up": {"mycroft.mic.unmute": KEY_MICMUTE},
        "switch_on": {"mycroft.mic.mute": 14},
        "switch_off": {"mycroft.mic.unmute": 14},
    },
    "mark1": {
        "key_down": {
            "ovos.mic.listen": 582,
            "mycroft.volume.increase": 115,
            "mycroft.volume.decrease": 114,
            "mycroft.mic.mute.toggle": 248,
        },
    },
    "respeaker": {"key_down": {"ovos.mic.listen": 582}},
    "aiy": {"key_down": {"ovos.mic.listen": 582}},
}

SECTIONS = ("key_down", "key_up", "switch_on", "switch_off")


def resolve_mappings(config):
    """Board preset merged with the user sections.

    A user entry replaces a preset entry that has the same message or the same key.
    """
    board = config.get("board")
    if board is not None and board not in BOARDS:
        raise ValueError(f"unknown board {board!r}, expected one of {sorted(BOARDS)}")
    preset = BOARDS.get(board, {})
    merged = {}
    for section in SECTIONS:
        user = config.get(section, {})
        merged[section] = {
            msg: key for msg, key in preset.get(section, {}).items()
            if msg not in user and key not in user.values()}
        merged[section].update(user)
    # A mute switch is the key KEY_MICMUTE in older overlays and the switch SW_MUTE_DEVICE in
    # newer ones. A config that maps both the press and the release of key 248 describes a
    # switch, so it also maps SW_MUTE_DEVICE, unless a switch section already maps it.
    down = [m for m, k in merged["key_down"].items() if k == KEY_MICMUTE]
    up = [m for m, k in merged["key_up"].items() if k == KEY_MICMUTE]
    switch_mapped = any(SW_MUTE_DEVICE in merged[s].values() for s in ("switch_on", "switch_off"))
    if down and up and not switch_mapped:
        merged["switch_on"].update({m: SW_MUTE_DEVICE for m in down})
        merged["switch_off"].update({m: SW_MUTE_DEVICE for m in up})
    return merged
