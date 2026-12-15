import time
from unittest.mock import patch

from ovos_utils.fakebus import FakeBus

from ovos_phal_plugin_hotkeys import HotKeysPlugin


def test_plugin_thread_survives_start():
    # run() starts inside PHALPlugin.__init__, before HotKeysPlugin.__init__ returns
    with patch("ovos_phal_plugin_hotkeys.keyboard.read_event", side_effect=lambda: time.sleep(10)), \
            patch("ovos_phal_plugin_hotkeys.SwitchWatcher.start") as start:
        plugin = HotKeysPlugin(bus=FakeBus(), config={"board": "mark2"})
        deadline = time.monotonic() + 2
        while not start.called and time.monotonic() < deadline:
            time.sleep(0.01)
        assert start.called
        assert plugin.is_alive()
        assert plugin.mappings["switch_on"] == {"mycroft.mic.mute": 14}
