import pytest

from ovos_phal_plugin_hotkeys.boards import resolve_mappings


def test_no_board_keeps_user_sections():
    m = resolve_mappings({"key_down": {"a": 1}})
    assert m == {"key_down": {"a": 1}, "key_up": {}, "switch_on": {}, "switch_off": {}}


def test_mark2_preset():
    m = resolve_mappings({"board": "mark2"})
    assert m["key_down"] == {"ovos.mic.listen": 582, "mycroft.volume.increase": 115,
                             "mycroft.volume.decrease": 114}
    assert m["switch_on"] == {"mycroft.mic.mute": 14}
    assert m["switch_off"] == {"mycroft.mic.unmute": 14}


def test_mark1_preset():
    m = resolve_mappings({"board": "mark1"})
    assert m["key_down"]["mycroft.mic.mute.toggle"] == 248
    assert m["key_down"]["ovos.mic.listen"] == 582
    assert m["switch_on"] == {}


@pytest.mark.parametrize("board", ["respeaker", "aiy"])
def test_single_button_boards(board):
    assert resolve_mappings({"board": board})["key_down"] == {"ovos.mic.listen": 582}


def test_user_overrides_same_message():
    m = resolve_mappings({"board": "mark2", "key_down": {"ovos.mic.listen": 200}})
    assert m["key_down"]["ovos.mic.listen"] == 200
    assert 582 not in m["key_down"].values()


def test_user_key_replaces_preset_entry_with_same_key():
    m = resolve_mappings({"board": "mark2", "key_down": {"my.msg": 582}})
    assert m["key_down"]["my.msg"] == 582
    assert "ovos.mic.listen" not in m["key_down"]
    assert m["key_down"]["mycroft.volume.increase"] == 115


def test_user_switch_override():
    m = resolve_mappings({"board": "mark2", "switch_on": {"x.mute": 14}})
    assert m["switch_on"] == {"x.mute": 14}
    assert m["switch_off"] == {"mycroft.mic.unmute": 14}


def test_unknown_board_raises():
    with pytest.raises(ValueError):
        resolve_mappings({"board": "mark3"})
