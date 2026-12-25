"""Compare the README and docs/ with the source. Standard library only; imports no package code."""
import ast
import json
import re
import sys
import tomllib
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
SRC = ROOT / "ovos_phal_plugin_hotkeys"
PAGES = [ROOT / "README.md", *sorted((ROOT / "docs").glob("*.md"))]
errors = []


def text(path):
    return (ROOT / path).read_text(encoding="utf-8")


def check(what, doc, code):
    if doc != code:
        errors.append(f"{what}: docs {doc!r} != code {code!r}")


def table(page, header):
    """Rows of the markdown table that has this header line."""
    lines = text(page).splitlines()
    rows = []
    for line in lines[lines.index(header) + 2:]:
        if not line.startswith("|"):
            break
        rows.append([cell.strip() for cell in line.strip("|").split("|")])
    return rows


def boards_source():
    constants, values = {}, {}
    for node in ast.parse(text("ovos_phal_plugin_hotkeys/boards.py")).body:
        if isinstance(node, ast.Assign):
            name = node.targets[0].id
            if isinstance(node.value, ast.Constant):
                constants[name] = node.value.value
            values[name] = node.value

    class Inline(ast.NodeTransformer):
        def visit_Name(self, node):
            return ast.Constant(constants[node.id])

    return (ast.literal_eval(Inline().visit(values["BOARDS"])),
            ast.literal_eval(values["SECTIONS"]))


def config_keys(sections):
    """Config keys that the plugin reads, with the default cell that the README must show."""
    keys = {section: "`{}`" for section in sections}
    for name in ("__init__.py", "boards.py"):
        for node in ast.walk(ast.parse((SRC / name).read_text())):
            if (isinstance(node, ast.Call) and isinstance(node.func, ast.Attribute)
                    and node.func.attr == "get" and ast.unparse(node.func.value).endswith("config")
                    and isinstance(node.args[0], ast.Constant)):
                default = node.args[1] if len(node.args) > 1 else None
                keys[node.args[0].value] = f"`{ast.unparse(default)}`" if default else "not set"
    return keys


def log_templates():
    """Each LOG or warnings message of the package, with placeholders as <>."""
    out = []
    for path in SRC.rglob("*.py"):
        for node in ast.walk(ast.parse(path.read_text())):
            if not (isinstance(node, ast.Call) and isinstance(node.func, ast.Attribute)
                    and node.func.attr in ("info", "error", "warning", "warn") and node.args):
                continue
            arg = node.args[0]
            if isinstance(arg, ast.Constant):
                out.append(arg.value)
            elif isinstance(arg, ast.JoinedStr):
                out.append("".join(p.value if isinstance(p, ast.Constant) else "<>" for p in arg.values))
    return out


boards, sections = boards_source()
project = tomllib.loads(text("pyproject.toml"))["project"]
package = project["name"]
entry = next(iter(project["entry-points"]["opm.phal"]))
keys = config_keys(sections)

# preset table
code_rows = sorted((b, s, c, m) for b, secs in boards.items()
                   for s, entries in secs.items() for m, c in entries.items())
doc_rows = sorted((r[0].strip("`"), r[1].strip("`"), int(r[2].split()[0]), r[3].strip("`"))
                  for r in table("docs/boards.md", "| Board | Section | Code | Message |"))
check("docs/boards.md preset table", doc_rows, code_rows)

# config key table; `enabled` belongs to ovos-PHAL, not to this repository
readme_keys = {r[0].strip("`"): r for r in table("README.md", "| Key | Default | Effect |")}
check("README config keys", sorted(set(readme_keys) - {"enabled"}), sorted(keys))
for key, default in keys.items():
    if key in readme_keys:
        check(f"README default of {key}", readme_keys[key][1], default)
check("README board names", sorted(re.findall(r"`(\w+)`", readme_keys["board"][2])), sorted(boards))

# preset message table
messages = sorted({m for secs in boards.values() for entries in secs.values() for m in entries})
doc_messages = sorted(r[0].strip("`") for r in table("docs/configuration.md", "| Message | What receives it |"))
check("docs/configuration.md message table", doc_messages, messages)

# log message table
templates = log_templates()
log_rows = table("docs/input-devices.md", "| Log text | Meaning |")
for row in log_rows:
    wanted = re.sub(r"<[a-z]+>", "<>", row[0].strip("`"))
    if not any(t.startswith(wanted) for t in templates):
        errors.append(f"docs/input-devices.md: no log message starts with {wanted!r}")

# mycroft.conf blocks
blocks = 0
for page in PAGES:
    for block in re.findall(r"^ *```json\n(.*?)^ *```", page.read_text(), re.S | re.M):
        blocks += 1
        config = json.loads(block)
        check(f"{page.name} top keys", list(config), ["PHAL"])
        check(f"{page.name} plugin name", list(config["PHAL"]), [entry])
        for key, value in config["PHAL"].get(entry, {}).items():
            if key not in keys and key != "enabled":
                errors.append(f"{page.name}: unknown config key {key!r}")
            if key == "board" and value not in boards:
                errors.append(f"{page.name}: unknown board {value!r}")
            if key in sections and not all(isinstance(v, int) for v in value.values()):
                errors.append(f"{page.name}: {key} must map messages to integer codes")

if f"uv pip install --prerelease=allow {package}" not in text("README.md"):
    errors.append(f"README.md: no install line for {package}")

print(f"compared: {len(code_rows)} preset entries, {len(keys)} config keys, {len(messages)} messages, "
      f"{len(log_rows)} log messages, {blocks} config blocks, {len(PAGES)} pages")
print("not compared: the `enabled` default (ovos-PHAL), key names, driver behaviour, receivers of messages")
for error in errors:
    print("FAIL", error)
print(f"differences: {len(errors)}")
sys.exit(1 if errors else 0)
