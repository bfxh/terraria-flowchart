"""Generate tools/_tmod_paths.json for THIS machine.

This file contains absolute paths and is gitignored. Run it first after cloning,
or whenever the installed Mod set changes:

    python tools/bootstrap.py
"""
import json
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
from tmod_paths import locate  # noqa: E402

OUT = os.path.join(HERE, "_tmod_paths.json")


def main():
    paths, enabled = locate()
    with open(OUT, "w", encoding="utf-8") as fh:
        json.dump(paths, fh, ensure_ascii=False, indent=1)
    missing = [m for m in enabled if m not in paths]
    print("enabled mods : %d" % len(enabled))
    print("located .tmod: %d" % len(paths))
    print("wrote        : %s" % OUT)
    if missing:
        print("WARNING missing .tmod for: " + ", ".join(missing))
        print("Set TML_WORKSHOP to your steamapps/workshop/content/1281930 folder.")
    else:
        print("all enabled mods located; ready for extract_item_icons.py")
    return 0 if not missing else 1


if __name__ == "__main__":
    sys.exit(main())
