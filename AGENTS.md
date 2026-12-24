# AGENTS.md

`ovos-PHAL-plugin-hotkeys` is an `opm.phal` plugin.
It turns Linux key and switch events into OpenVoiceOS bus messages.

## Map

| Path | Content |
| :--- | :--- |
| `ovos_phal_plugin_hotkeys/__init__.py` | `HotKeysPlugin`: key strings, key codes, the event loop |
| `ovos_phal_plugin_hotkeys/boards.py` | `BOARDS` presets and `resolve_mappings` |
| `ovos_phal_plugin_hotkeys/switches.py` | `EV_SW` switch reader, standard library and `ovos_utils` logging only |
| `ovos_phal_plugin_hotkeys/keyboard/` | modified copy of `boppreh/keyboard` (MIT) |
| `ovos_phal_plugin_hotkeys/version.py` | version number that the release workflows write. Do not edit it |
| `tests/` | presets, plugin start, switch reader |
| `docs/` | user documentation and `check_examples.py`, which compares it with the code |

## Test and lint

```bash
uv venv .venv
uv pip install --python .venv/bin/python --prerelease=allow -e . pytest ruff==0.15.22
.venv/bin/pytest tests/
.venv/bin/ruff check . --exclude _gh_automations
python3 docs/check_examples.py
```

- `.github/workflows/build-tests.yml` builds and installs the package. It sets no `test_path`, so CI runs no test. Run the tests locally.
- `.github/workflows/lint.yml` runs `ruff check` with the `ruff` release that the shared `OpenVoiceOS/gh-automations` workflow pins.
- `.github/workflows/opm-check.yml` checks the plugin entry point.
- `license_check.yml`, `pip_audit.yml` and `repo-health.yml` check licenses, known vulnerabilities and required files.

## Rules that the tests enforce

- `run()` starts inside `PHALPlugin.__init__`, before `HotKeysPlugin.__init__` returns. Keep `mappings` usable from both (`tests/test_plugin.py`).
- A user entry replaces a preset entry with the same message or the same code, in the same section (`tests/test_boards.py`).
- A config that maps key 248 in `key_down` and `key_up` also maps switch 14 (`tests/test_boards.py`).
- The plugin sends the current switch state at start, then each change (`tests/test_switches.py`).

## Documentation

A change to `BOARDS`, to a config key or to a log message needs the matching change in `docs/` or the README.
`docs/check_examples.py` fails when the preset codes and messages, the config key names or the defaults of `board` and `debug` differ from the code.
It expects the default `{}` for `key_down`, `key_up`, `switch_on` and `switch_off`, and it does not read that default from the code.
It does not check the `KEY_*` and `SW_*` names in `docs/boards.md`.
It fails when a configuration block has an unknown plugin name, config key or board.
It fails when no message in the code starts with the text of a log table row.
It does not find a log message that the pages do not list.
It does not check the `debug` log line in `docs/configuration.md`.
