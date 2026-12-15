# Hotkeys plugin

The plugin turns Linux input events into bus messages. It handles keys (`EV_KEY`) and switches (`EV_SW`).

## Boards

Set `board` to load a built-in mapping. Entries that you set yourself override the preset.

| Board | Input device | Key 582 (button) | Key 115 / 114 | Key 248 | Switch 14 |
| :--- | :--- | :--- | :--- | :--- | :--- |
| `mark2` | `soc:sj201_buttons` | `ovos.mic.listen` | `mycroft.volume.increase` / `mycroft.volume.decrease` | down: `mycroft.mic.mute`, up: `mycroft.mic.unmute` | on: `mycroft.mic.mute`, off: `mycroft.mic.unmute` |
| `mark1` | `Mycroft Mark 1 faceplate` | `ovos.mic.listen` | `mycroft.volume.increase` / `mycroft.volume.decrease` | `mycroft.mic.mute.toggle` | none |
| `respeaker` | 2-mic HAT driver | `ovos.mic.listen` | none | none | none |
| `aiy` | AIY voice bonnet | `ovos.mic.listen` | none | none | none |

An unknown `board` value raises an error at start.

### Keys that the plugin does not map

- `KEY_POWER` (116) and `KEY_RESTART` (408): systemd-logind handles them. Do not map them here.
- `KEY_WPS_BUTTON` (529): the Mark 1 firmware menu sends it. No preset maps it. You can map it in `key_down`.

## Configuration

| Key | Type | Meaning |
| :--- | :--- | :--- |
| `board` | string | Preset name. |
| `key_down` | object | Bus message to key, sent when the key goes down. |
| `key_up` | object | Bus message to key, sent when the key goes up. |
| `switch_on` | object | Bus message to switch code, sent when the switch closes (value 1). |
| `switch_off` | object | Bus message to switch code, sent when the switch opens (value 0). |
| `debug` | bool | Log every key event. |

A key is a scan code (integer) or a combination (string, for example `"shift+m"`). A switch code is an integer from `linux/input-event-codes.h`. `SW_MUTE_DEVICE` is 14.

A user entry replaces a preset entry when both use the same message, or when both use the same key or switch code.

The presets send the canonical message `ovos.mic.listen`. The plugin requires `ovos-bus-client` 2.8.3a1 or later, which also sends the legacy message `mycroft.mic.listen` for each canonical message, so a listener that knows only the legacy message also starts to listen.

The VocalFusionDriver overlays report the Mark II mute switch as the key `KEY_MICMUTE` (248). The mycroft-sj201-dkms overlays report it as the switch `SW_MUTE_DEVICE` (14). When a config maps key 248 under both `key_down` and `key_up`, the plugin also maps switch 14 to the same messages, unless `switch_on` or `switch_off` maps switch 14. A Mark II config from ovos-installer thus works with both overlays. The `mark2` preset maps both.

```json
"PHAL": {
    "ovos-PHAL-plugin-hotkeys": {
        "board": "mark2",
        "key_down": {
            "ovos.mic.listen": 582,
            "ovos.common_play.play_pause": 164
        },
        "switch_on": {"mycroft.mic.mute": 14},
        "switch_off": {"mycroft.mic.unmute": 14}
    }
}
```

## Switches

The plugin finds every input device whose capability bitmap in `/proc/bus/input/devices` (`B: SW=`) contains a configured switch code. For each device it:

1. Reads the current switch state with the `EVIOCGSW` ioctl and sends the matching message once, when the plugin starts. A service that subscribes after that message does not get it.
2. Sends a message for every later change.

The plugin reads the device with `struct` only. It needs no extra package.

## Topics

| Message | Receiver |
| :--- | :--- |
| `ovos.mic.listen` | ovos-dinkum-listener starts to record. |
| `mycroft.mic.mute`, `mycroft.mic.unmute`, `mycroft.mic.mute.toggle` | ovos-dinkum-listener. |
| `mycroft.volume.increase`, `mycroft.volume.decrease` | ovos-PHAL-plugin-alsa and ovos-dinkum-listener. |

The mute messages have no canonical `ovos.*` name.

## Find key codes

Set `debug` to `true`. The log shows each event, for example:

```
DEBUG {"event_type": "down", "scan_code": 115, "name": "unknown", "time": 1711050858.940323, "device": "/dev/input/event3", "is_keypad": false, "modifiers": []}
```

Use the `scan_code` integer in the configuration. Some devices send wrong codes. The user must be in the `input` group (see [boppreh/keyboard#312](https://github.com/boppreh/keyboard/issues/312)).

## Drivers

- Mark II: [mycroft-sj201-dkms](https://github.com/OpenVoiceOS/mycroft-sj201-dkms). Buttons are keys. The mute slide switch is `SW_MUTE_DEVICE`; value 1 means muted.
- Mark 1: [mycroft-mark1-dkms](https://github.com/OpenVoiceOS/mycroft-mark1-dkms). The knob click is `KEY_VOICECOMMAND`, the knob turn is `KEY_VOLUMEUP` or `KEY_VOLUMEDOWN`, and a hold of 3 seconds is `KEY_MICMUTE` (thalovant firmware only). Drivers before these codes send `BTN_0` and `REL_DIAL`. The `mark1` preset does not map them.
