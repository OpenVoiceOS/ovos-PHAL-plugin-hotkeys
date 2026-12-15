# ovos-PHAL-plugin-hotkeys

PHAL plugin that maps key presses, key combinations and hardware switches to OVOS bus messages.

## Install

```
uv pip install ovos-PHAL-plugin-hotkeys
```

The user that runs OVOS must be in the `tty` and `input` groups. The plugin reads `/dev/input/event*`.

## Configure

Set `board` to load the default buttons of your hardware:

```json
"PHAL": {
    "ovos-PHAL-plugin-hotkeys": {
        "board": "mark2"
    }
}
```

Supported boards: `mark2`, `mark1`, `respeaker`, `aiy`. Your own `key_down`, `key_up`, `switch_on` and `switch_off` entries override the preset.

See [docs/index.md](docs/index.md) for the board table, the full configuration and the topics.

## Credits

- Keyboard handling comes from the [boppreh/keyboard](https://github.com/boppreh/keyboard) package.
- The Mark II button and mute-switch driver is [mycroft-sj201-dkms](https://github.com/OpenVoiceOS/mycroft-sj201-dkms).
