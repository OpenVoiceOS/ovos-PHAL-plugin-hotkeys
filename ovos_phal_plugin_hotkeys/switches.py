"""Read EV_SW switch events from Linux input devices, with no dependencies."""
import fcntl
import struct
from threading import Thread

from ovos_utils.log import LOG

EV_SW = 0x05
EVENT_FORMAT = "llHHi"
EVENT_SIZE = struct.calcsize(EVENT_FORMAT)
LONG_BITS = struct.calcsize("l") * 8
SW_MAX = 0x10
PROC_DEVICES = "/proc/bus/input/devices"


def eviocgsw(length):
    """EVIOCGSW(len): read the current switch states (_IOR('E', 0x1b, len))."""
    return (2 << 30) | (length << 16) | (ord("E") << 8) | 0x1b


def find_switch_devices(codes, proc_path=PROC_DEVICES):
    """Event device paths that report at least one of the switch codes."""
    with open(proc_path) as f:
        blocks = f.read().split("\n\n")
    paths = []
    for block in blocks:
        sw = [line[6:] for line in block.splitlines() if line.startswith("B: SW=")]
        handlers = [line for line in block.splitlines() if line.startswith("H: Handlers=")]
        if not sw or not handlers:
            continue
        bitmap = 0
        for word in sw[0].split():
            bitmap = (bitmap << LONG_BITS) | int(word, 16)
        event = [h for h in handlers[0].split() if h.startswith("event")]
        if event and any(bitmap >> code & 1 for code in codes):
            paths.append("/dev/input/" + event[0])
    return paths


def read_switch_states(f, codes, ioctl=fcntl.ioctl):
    """Current value of each switch code, as {code: bool}."""
    buf = bytearray(SW_MAX // 8 + 1)
    ioctl(f, eviocgsw(len(buf)), buf)
    return {code: bool(buf[code // 8] >> (code % 8) & 1) for code in codes}


class SwitchWatcher:
    """Emit one message per switch change, and one for the initial position.

    on_map and off_map map a bus message type to a switch code.
    """

    def __init__(self, on_map, off_map, emit, ioctl=fcntl.ioctl):
        self.emit = emit
        self.ioctl = ioctl
        self.messages = {}
        for msg_type, code in on_map.items():
            self.messages.setdefault(code, {}).setdefault(True, []).append(msg_type)
        for msg_type, code in off_map.items():
            self.messages.setdefault(code, {}).setdefault(False, []).append(msg_type)

    def on_change(self, code, value):
        for msg_type in self.messages.get(code, {}).get(bool(value), []):
            LOG.info(f"switch {code}={int(bool(value))} -> {msg_type}")
            self.emit(msg_type)

    def emit_initial_state(self, f):
        for code, value in read_switch_states(f, self.messages, self.ioctl).items():
            self.on_change(code, value)

    def read_events(self, f):
        """Handle events until the stream ends."""
        while True:
            try:
                data = f.read(EVENT_SIZE)
            except OSError as e:
                LOG.error(f"switch device lost: {e}")
                return
            if len(data) < EVENT_SIZE:
                return
            _, _, ev_type, code, value = struct.unpack(EVENT_FORMAT, data)
            if ev_type == EV_SW and code in self.messages:
                self.on_change(code, value)

    def watch(self, path):
        f = open(path, "rb")
        self.emit_initial_state(f)
        Thread(target=self.read_events, args=(f,), daemon=True).start()

    def start(self, proc_path=PROC_DEVICES):
        if not self.messages:
            return
        try:
            paths = find_switch_devices(list(self.messages), proc_path)
        except OSError as e:
            LOG.error(f"cannot list input devices: {e}")
            return
        for path in paths:
            try:
                self.watch(path)
            except OSError as e:
                LOG.error(f"cannot read switch device {path}: {e}")
