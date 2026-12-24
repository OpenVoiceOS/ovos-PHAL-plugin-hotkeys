# Boards

<!-- agent-hint
covers: the board presets, the Mark II mute switch bridge, the Mark II and Mark 1 drivers
source: ovos_phal_plugin_hotkeys/boards.py, tests/test_boards.py
generated: no
verify: python3 docs/check_examples.py
see: configuration.md
-->

This page lists what each `board` preset maps, and which drivers send the events.

Set `board` to the name of your hardware:

```json
{
  "PHAL": {
    "ovos-PHAL-plugin-hotkeys": {
      "board": "mark1"
    }
  }
}
```

An unknown name raises `ValueError`, and `ovos-PHAL` logs that the plugin failed to load.
A preset does not select a device.
It applies to the events of each input device that the plugin reads.

## Preset entries

| Board | Section | Code | Message |
| :--- | :--- | :--- | :--- |
| `mark2` | `key_down` | 582 `KEY_VOICECOMMAND` | `ovos.mic.listen` |
| `mark2` | `key_down` | 115 `KEY_VOLUMEUP` | `mycroft.volume.increase` |
| `mark2` | `key_down` | 114 `KEY_VOLUMEDOWN` | `mycroft.volume.decrease` |
| `mark2` | `key_down` | 248 `KEY_MICMUTE` | `mycroft.mic.mute` |
| `mark2` | `key_up` | 248 `KEY_MICMUTE` | `mycroft.mic.unmute` |
| `mark2` | `switch_on` | 14 `SW_MUTE_DEVICE` | `mycroft.mic.mute` |
| `mark2` | `switch_off` | 14 `SW_MUTE_DEVICE` | `mycroft.mic.unmute` |
| `mark1` | `key_down` | 582 `KEY_VOICECOMMAND` | `ovos.mic.listen` |
| `mark1` | `key_down` | 115 `KEY_VOLUMEUP` | `mycroft.volume.increase` |
| `mark1` | `key_down` | 114 `KEY_VOLUMEDOWN` | `mycroft.volume.decrease` |
| `mark1` | `key_down` | 248 `KEY_MICMUTE` | `mycroft.mic.mute.toggle` |
| `respeaker` | `key_down` | 582 `KEY_VOICECOMMAND` | `ovos.mic.listen` |
| `aiy` | `key_down` | 582 `KEY_VOICECOMMAND` | `ovos.mic.listen` |

No preset maps `KEY_POWER` (116), `KEY_RESTART` (408) or `KEY_WPS_BUTTON` (529).

## Mark II

The device tree overlays of [mycroft-sj201-dkms](https://github.com/OpenVoiceOS/mycroft-sj201-dkms) connect the buttons and the mute slide switch to the kernel `gpio-keys` driver.
That driver reports the buttons as keys.
It reports the mute slide switch as the switch `SW_MUTE_DEVICE`, and value 1 means muted.
The VocalFusionDriver overlays report the same slide switch as the key `KEY_MICMUTE`.
The `mark2` preset maps both forms.

Your configuration can map key 248 under both `key_down` and `key_up`.
Then the plugin also maps switch 14 to the same messages.
It does not do this when `switch_on` or `switch_off` already maps switch 14.
The Mark II configuration that [ovos-installer](https://github.com/OpenVoiceOS/ovos-installer) writes has these two key entries, so it works with both forms.

## Mark 1

[mycroft-mark1-dkms](https://github.com/OpenVoiceOS/mycroft-mark1-dkms) makes the input device `Mycroft Mark 1 faceplate`.

| Action | Key that the driver sends |
| :--- | :--- |
| Knob click | `KEY_VOICECOMMAND`, after you release the knob |
| Knob turn | `KEY_VOLUMEUP` or `KEY_VOLUMEDOWN`, one for each step |
| Knob hold of 3 seconds, thalovant firmware only | `KEY_MICMUTE` |
| Firmware menu entries | `KEY_POWER`, `KEY_RESTART`, `KEY_WPS_BUTTON` |

By default, `systemd-logind` powers off on `KEY_POWER` and reboots on `KEY_RESTART`.
The plugin does not take these keys away from other programs.

A driver that sends `BTN_0` and `REL_DIAL` does not match the `mark1` preset.
The plugin does not read `REL_DIAL` events.

---
[← Prev](configuration.md) · [Home](index.md) · [Next →](input-devices.md)
