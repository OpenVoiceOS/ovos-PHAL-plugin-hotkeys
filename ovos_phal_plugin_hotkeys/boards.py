"""Built-in button mappings per board."""

BOARDS = {
    "mark2": {
        "key_down": {
            "ovos.mic.listen": 582,
            "mycroft.volume.increase": 115,
            "mycroft.volume.decrease": 114,
        },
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
    return merged
