# Configuration

<!-- agent-hint
covers: the config sections, key codes, key strings, override rules, debug, the preset messages
source: ovos_phal_plugin_hotkeys/__init__.py, ovos_phal_plugin_hotkeys/boards.py, ovos_phal_plugin_hotkeys/keyboard/__init__.py, ovos_phal_plugin_hotkeys/keyboard/_nixkeyboard.py
generated: no
verify: python3 docs/check_examples.py
see: boards.md, input-devices.md
-->

This page shows how to map keys and switches to bus messages.

## Example

This configuration has no preset.
It maps a microphone button, a play/pause key and a mute switch.

```json
{
  "PHAL": {
    "ovos-PHAL-plugin-hotkeys": {
      "key_down": {
        "ovos.mic.listen": 582,
        "ovos.common_play.play_pause": 164
      },
      "switch_on": {
        "mycroft.mic.mute": 14
      },
      "switch_off": {
        "mycroft.mic.unmute": 14
      }
    }
  }
}
```

The plugin reads the configuration when it starts.
Restart the `ovos-PHAL` service after a change.

## Sections

`key_down`, `key_up`, `switch_on` and `switch_off` are objects.
In each object, the name is the bus message and the value is the key or the switch code.
A message has one value in a section.
Several messages can use the same key or switch code, and the plugin sends all of them.
The messages carry no data.

## Key codes

A key code is an integer from the Linux header `linux/input-event-codes.h`.
The plugin calls it the scan code.
Write it as a JSON number.
The plugin reads a value in quotes as a key string.

When a device sends auto-repeat events for a held key, the plugin sends the `key_down` message again for each event.

A switch code is also an integer from the same header, and you write it as a JSON number.
`SW_MUTE_DEVICE` is 14.

## Key strings

A `key_down` or `key_up` value can also be a string, such as `"m"` or `"shift+m"`.
The plugin gets the key names from the command `xmodmap -pke`.
Thus a key string needs the `xmodmap` command and an X display that the service can reach.
Without them, or with an unknown name, the plugin raises `ValueError` at start, and `ovos-PHAL` logs that the plugin failed to load.
A key string that has only the names `ctrl`, `alt`, `shift` or `windows` raises no error in this case, and it sends no message.

A key string in `key_down` sends its message when its keys are down and no other key is held.

Use key codes in `key_up`.
A key string in `key_up` does not send its message when you release the key.

## Presets and your entries

`board` loads a [preset](boards.md).
The plugin merges your sections into the preset, one section at a time.
Your entry replaces a preset entry in the same section when the two use the same message, or the same key or switch code.
All other preset entries stay.

## Turn the plugin off

Set `enabled` to `false`:

```json
{
  "PHAL": {
    "ovos-PHAL-plugin-hotkeys": {
      "enabled": false
    }
  }
}
```

## Find a key code

1. Set `debug` to `true`:

   ```json
   {
     "PHAL": {
       "ovos-PHAL-plugin-hotkeys": {
         "debug": true
       }
     }
   }
   ```

2. Restart the service and press the key.
3. Read the log. The message of each key event starts with `down -` or `up -`.
4. Use the `scan_code` value of that message in your configuration.
5. Set `debug` to `false`.

The message also has `event_type`, `name`, `time`, `device`, `is_keypad` and `modifiers`.
While `debug` is true, the log holds every key that you press, and this includes passwords.
`debug` shows key events only, not switch events.

## Preset messages

These are the messages of the presets.
You can map any other bus message.

| Message | What receives it |
| :--- | :--- |
| `ovos.mic.listen` | `ovos-dinkum-listener` starts to record. |
| `mycroft.mic.mute` | `ovos-dinkum-listener` mutes the microphone. |
| `mycroft.mic.unmute` | `ovos-dinkum-listener` unmutes the microphone. |
| `mycroft.mic.mute.toggle` | `ovos-dinkum-listener` changes the mute state. |
| `mycroft.volume.increase` | [ovos-PHAL-plugin-alsa](https://github.com/OpenVoiceOS/ovos-PHAL-plugin-alsa) raises the volume. |
| `mycroft.volume.decrease` | [ovos-PHAL-plugin-alsa](https://github.com/OpenVoiceOS/ovos-PHAL-plugin-alsa) lowers the volume. |

By default, `ovos-bus-client` also sends `mycroft.mic.listen` when the plugin sends `ovos.mic.listen`.
A listener that knows only `mycroft.mic.listen` thus starts to record too.

---
[Home](index.md) · [Next →](boards.md)
