# Input devices

<!-- agent-hint
covers: which input devices the plugin reads, switch handling, permissions, log messages
source: ovos_phal_plugin_hotkeys/switches.py, ovos_phal_plugin_hotkeys/keyboard/_nixcommon.py, ovos_phal_plugin_hotkeys/keyboard/_nixkeyboard.py
generated: no
verify: python3 docs/check_examples.py
see: configuration.md
-->

This page tells you which devices the plugin reads and how to find the cause when a button does nothing.

## Keys

The plugin reads each device that has the `kbd` handler in `/proc/bus/input/devices`.
If it finds none there, it looks for `*-event-kbd` links in `/dev/input/by-id`, then in `/dev/input/by-path`.
It selects the devices once, at start.
Restart the service after you connect a new keyboard or button device.

The plugin reads the events of all these devices, not only the events of your mapped keys.
It does not grab the devices, so other programs also get each key press.

## Switches

For switches, the plugin selects each device whose `B: SW=` line in `/proc/bus/input/devices` has a configured switch code.
It selects these devices once, at start.
For each device, it does these steps:

1. It reads the state of each configured switch code and sends the matching message. A service that subscribes later does not get this message.
2. It sends a message for each later change.

With more than one switch code in the configuration, the plugin reads every code from each selected device.
A code that a device does not have reads as 0.
The plugin can thus send the `switch_off` message of that code at start.

## Permissions

The user of the service needs read access to `/dev/input/event*`.
Usually the `input` group gives this access.
Write access to `/dev/uinput` is not necessary.
Without it, the service prints a warning.

## Log messages

| Log text | Meaning |
| :--- | :--- |
| `hotkey down <key> -> <message>` | A mapped key went down, and the plugin sent the message. |
| `hotkey up <key> -> <message>` | A mapped key went up, and the plugin sent the message. |
| `switch <code>=<value> -> <message>` | A switch had this value, and the plugin sent the message. |
| `Failed to read device '<path>'. You must be in the 'input' group` | The user cannot read the device. |
| `cannot read switch device <path>: <error>` | The plugin cannot open a switch device. |
| `cannot list input devices: <error>` | The plugin cannot read `/proc/bus/input/devices`. |
| `switch device lost: <error>` | A switch device stopped. Restart the service. |
| `[WARNING] xmodmap not available!` | Key strings do not work. Key codes and switches work. |
| `Failed to create a device file using` | The plugin cannot write to `/dev/uinput`. Keys and switches still work. This text is a Python warning on standard error, not an entry of the OVOS log. |

---
[← Prev](boards.md) · [Home](index.md)
