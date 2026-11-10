"""Locate the enabled tModLoader mods on THIS machine.

No hardcoded machine-specific paths: the Mods folder is derived from the user
profile, and Steam workshop folders are probed across drives. Override with:

    TML_WORKSHOP   full path to steamapps/workshop/content/1281930
    TML_MODS_DIR   full path to tModLoader/Mods (if not the default)
"""
import json
import os

APP_ID = "1281930"


def local_mods_dir():
    override = os.environ.get("TML_MODS_DIR")
    if override:
        return override
    return os.path.join(os.path.expanduser("~"), "Documents", "My Games",
                        "Terraria", "tModLoader", "Mods")


def enabled_ids():
    path = os.path.join(local_mods_dir(), "enabled.json")
    if not os.path.exists(path):
        raise SystemExit("enabled.json not found: %s\nSet TML_MODS_DIR to your tModLoader Mods folder." % path)
    with open(path, encoding="utf-8") as fh:
        return json.load(fh)


def workshop_roots():
    roots = []
    env = os.environ.get("TML_WORKSHOP")
    if env:
        roots.append(env)
    rels = (
        "SteamLibrary/steamapps/workshop/content/" + APP_ID,
        "Steam/steamapps/workshop/content/" + APP_ID,
        "Program Files (x86)/Steam/steamapps/workshop/content/" + APP_ID,
        "Program Files/Steam/steamapps/workshop/content/" + APP_ID,
        "Games/SteamLibrary/steamapps/workshop/content/" + APP_ID,
    )
    for letter in "CDEFGHIJKLMNOPQRSTUVWXYZAB":
        drive = letter + ":/"
        if not os.path.isdir(drive):
            continue
        for rel in rels:
            p = os.path.join(drive, rel)
            if os.path.isdir(p) and p not in roots:
                roots.append(p)
    return roots


def locate():
    """Return ({internal_name: tmod_path}, enabled_name_list)."""
    enabled = enabled_ids()
    roots = workshop_roots() + [local_mods_dir()]
    found = {}
    for root in roots:
        if not os.path.isdir(root):
            continue
        for dirpath, _, filenames in os.walk(root):
            for fn in filenames:
                if not fn.endswith(".tmod"):
                    continue
                internal = fn[:-5]
                if internal not in enabled:
                    continue
                p = os.path.join(dirpath, fn)
                old = found.get(internal)
                if old is None or os.path.getmtime(p) > os.path.getmtime(old):
                    found[internal] = p
    return found, enabled
