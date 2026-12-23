# Hotkeys plugin documentation

<!-- agent-hint
covers: the reading order of the documentation pages
source: ovos_phal_plugin_hotkeys/__init__.py, ovos_phal_plugin_hotkeys/switches.py
generated: no
verify: python3 docs/check_examples.py
see: ../README.md
-->

The plugin turns a key press or a switch change into an OpenVoiceOS bus message.

```mermaid
flowchart LR
    K["Key event (EV_KEY)"] --> P["ovos-PHAL-plugin-hotkeys"]
    S["Switch event (EV_SW)"] --> P
    P --> B["Bus message"]
```

To install the plugin, see the [README](../README.md).

| Page | What you get there |
| :--- | :--- |
| [Configuration](configuration.md) | Key codes, key strings, override rules, messages, and how to find a code. |
| [Boards](boards.md) | Each preset entry, and the drivers of the Mark II and the Mark 1. |
| [Input devices](input-devices.md) | Which devices the plugin reads, how switches work, and what the log says. |
