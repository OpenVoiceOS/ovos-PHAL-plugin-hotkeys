import io
import struct
import time

from ovos_phal_plugin_hotkeys import switches

from ovos_phal_plugin_hotkeys.switches import (
    EV_SW, EVENT_FORMAT, SwitchWatcher, eviocgsw, find_switch_devices, read_switch_states)

PROC = """I: Bus=0019 Vendor=0001 Product=0001 Version=0100
N: Name="soc:sj201_buttons"
H: Handlers=kbd event1
B: PROP=0
B: EV=100023
B: KEY=4000000000000 0 0 0 0 0 0 0
B: SW=4000

I: Bus=0003 Vendor=1 Product=2 Version=0100
N: Name="usb keyboard"
H: Handlers=sysrq kbd event4
B: EV=120013
B: KEY=1 0
"""


def ev(ev_type, code, value):
    return struct.pack(EVENT_FORMAT, 0, 0, ev_type, code, value)


def fake_ioctl(set_bits):
    def ioctl(f, request, buf):
        assert request == eviocgsw(len(buf))
        for bit in set_bits:
            buf[bit // 8] |= 1 << (bit % 8)
    return ioctl


def make_watcher(ioctl=fake_ioctl([]), on=None, off=None):
    out = []
    watcher = SwitchWatcher({"mute": 14} if on is None else on,
                            {"unmute": 14} if off is None else off, out.append, ioctl)
    return watcher, out


def test_eviocgsw_request_number():
    assert eviocgsw(3) == 0x8003451b


def test_find_devices_by_switch_bitmap(tmp_path):
    proc = tmp_path / "devices"
    proc.write_text(PROC)
    assert find_switch_devices([14], str(proc)) == ["/dev/input/event1"]
    assert find_switch_devices([3], str(proc)) == []


def test_read_switch_states():
    assert read_switch_states(None, [14, 0], fake_ioctl([14])) == {14: True, 0: False}


def test_initial_state_muted_emits_mute():
    watcher, out = make_watcher(fake_ioctl([14]))
    watcher.emit_initial_state(None)
    assert out == ["mute"]


def test_initial_state_unmuted_emits_unmute():
    watcher, out = make_watcher(fake_ioctl([]))
    watcher.emit_initial_state(None)
    assert out == ["unmute"]


def test_event_stream_emits_each_change():
    watcher, out = make_watcher()
    stream = io.BytesIO(ev(EV_SW, 14, 1) + ev(EV_SW, 14, 0) + ev(EV_SW, 14, 1))
    watcher.read_events(stream)
    assert out == ["mute", "unmute", "mute"]


def test_event_stream_ignores_keys_and_other_switches():
    watcher, out = make_watcher()
    stream = io.BytesIO(ev(1, 14, 1) + ev(EV_SW, 3, 1) + ev(0, 0, 0))
    watcher.read_events(stream)
    assert out == []


def test_unmapped_edge_emits_nothing():
    watcher, out = make_watcher(off={})
    watcher.read_events(io.BytesIO(ev(EV_SW, 14, 0)))
    assert out == []


def test_start_emits_initial_state_then_events(tmp_path, monkeypatch):
    device = tmp_path / "event1"
    device.write_bytes(ev(EV_SW, 14, 0) + ev(EV_SW, 14, 1))
    monkeypatch.setattr(switches, "find_switch_devices", lambda codes, proc: [str(device)])
    watcher, out = make_watcher(fake_ioctl([14]))
    watcher.start()
    deadline = time.monotonic() + 2
    while len(out) < 3 and time.monotonic() < deadline:
        time.sleep(0.01)
    assert out == ["mute", "unmute", "mute"]


def test_start_without_proc_file_emits_nothing(tmp_path):
    watcher, out = make_watcher(fake_ioctl([14]))
    watcher.start(str(tmp_path / "missing"))
    assert out == []
