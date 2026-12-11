"""Check every selected desktop library and dependency in the extension manifest."""
import argparse
from pathlib import Path
import re

parser = argparse.ArgumentParser(description=__doc__)
parser.add_argument("--platform", required=True, choices=("windows", "linux", "macos"))
parser.add_argument("--arch", default="x86_64")
parser.add_argument("--addon", type=Path, default=Path("demo/addons/fmod"))
args = parser.parse_args()
manifest = (args.addon / "fmod.gdextension").read_text()
section = ""
selected = False
expected = set()
for line in manifest.splitlines():
    if line.startswith("["):
        section = line
        continue
    key = re.match(r"(\w+)\.(editor|debug|release)(?:\.(\w+))?\s*=", line)
    if key:
        selected = key[1] == args.platform and (key[3] is None or key[3] == args.arch)
    if selected and section in ("[libraries]", "[dependencies]"):
        path = re.search(r'"(res://addons/fmod/[^\"]+|libs/[^\"]+)"', line)
        if path:
            expected.add(args.addon / path[1].removeprefix("res://addons/fmod/"))
missing = sorted(str(path) for path in expected if not path.exists())
if not expected or missing:
    raise SystemExit("Missing desktop package files:\n" + "\n".join(missing))
print(f"All {len(expected)} {args.platform}/{args.arch} libraries and dependencies exist.")
