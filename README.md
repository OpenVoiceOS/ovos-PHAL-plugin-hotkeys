# ovos-PHAL-plugin-hotkeys

<!-- agent-hint
covers: what the plugin does, install, permissions, configuration keys, one example
source: ovos_phal_plugin_hotkeys/__init__.py, ovos_phal_plugin_hotkeys/boards.py, pyproject.toml
generated: no
verify: python3 docs/check_examples.py
see: docs/index.md
-->

This [OpenVoiceOS](https://github.com/OpenVoiceOS) PHAL plugin sends a bus message when you press a key or move a hardware switch.
Use it for the buttons of a device or for the keys of a keyboard.
It reads Linux input devices, so it needs Linux.

## Install

```bash
uv pip install --prerelease=allow ovos-PHAL-plugin-hotkeys
```

Run this command in the environment of the [ovos-PHAL](https://github.com/OpenVoiceOS/ovos-PHAL) service, then restart the service.
`--prerelease=allow` is necessary because the first version with board presets and switches is the prerelease `0.2.0a1`.

The user that runs the service must have read access to `/dev/input/event*`.
The `input` group usually gives this access:

```bash
sudo usermod -a -G input $USER
```

Log in again after this command.

## Configuration

`ovos-PHAL` loads the plugin when the plugin is installed.
With no `board` and no mapping, the plugin sends no message.
Put the settings in `mycroft.conf`:

```json
{
  "PHAL": {
    "ovos-PHAL-plugin-hotkeys": {
      "board": "mark2"
    }
  }
}
```

| Key | Default | Effect |
| :--- | :--- | :--- |
| `board` | not set | Loads a preset: `mark2`, `mark1`, `respeaker` or `aiy`. |
| `key_down` | `{}` | Maps a bus message to a key. The plugin sends it when the key goes down. |
| `key_up` | `{}` | Maps a bus message to a key. The plugin sends it when the key goes up. |
| `switch_on` | `{}` | Maps a bus message to a switch code. The plugin sends it when the switch value is 1. |
| `switch_off` | `{}` | Maps a bus message to a switch code. The plugin sends it when the switch value is 0. |
| `debug` | not set | When true, the plugin writes each key event to the log. |
| `enabled` | `true` | When `false`, `ovos-PHAL` does not load the plugin. |

## Example

This configuration keeps the Mark II preset and adds a play/pause key.
Key code 164 is `KEY_PLAYPAUSE`.

```json
{
  "PHAL": {
    "ovos-PHAL-plugin-hotkeys": {
      "board": "mark2",
      "key_down": {
        "ovos.common_play.play_pause": 164
      }
    }
  }
}
```

## Documentation

| Page | What you get there |
| :--- | :--- |
| [Configuration](docs/configuration.md) | Key codes, key strings, override rules, messages, and how to find a code. |
| [Boards](docs/boards.md) | Each preset entry, and the drivers of the Mark II and the Mark 1. |
| [Input devices](docs/input-devices.md) | Which devices the plugin reads, how switches work, and what the log says. |
| [PHAL in the OVOS technical manual](https://openvoiceos.github.io/beta-technical-manual/phal/) | The PHAL service and how it loads plugins. |

## Credits

- `ovos_phal_plugin_hotkeys/keyboard/` is a modified copy of [boppreh/keyboard](https://github.com/boppreh/keyboard), under the MIT license.
- [mycroft-sj201-dkms](https://github.com/OpenVoiceOS/mycroft-sj201-dkms) supplies the device tree overlays for the Mark II buttons and mute switch.

## License

Apache-2.0. See [LICENSE](LICENSE).
