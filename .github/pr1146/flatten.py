"""Flatten stock Snapmaker U1 presets (resolve 'inherits') for --load-settings / --load-filaments.
usage: flatten.py PROFILES_DIR OUT_DIR"""
import json, os, sys
root, out = sys.argv[1], sys.argv[2]
idx = {}
for sub in ("machine", "process", "filament"):
    d = os.path.join(root, sub)
    for f in os.listdir(d):
        if f.endswith(".json"):
            j = json.load(open(os.path.join(d, f), encoding="utf-8-sig"))
            idx[(sub, j.get("name"))] = j

def flat(sub, name):
    j = idx[(sub, name)]
    base = flat(sub, j["inherits"]) if j.get("inherits") else {}
    merged = dict(base); merged.update(j)
    return merged

os.makedirs(out, exist_ok=True)
for sub, name, fn in [("machine", "Snapmaker U1 (0.4 nozzle)", "machine.json"),
                      ("process", "0.20mm Standard @Snapmaker U1 (0.4 nozzle)", "process.json"),
                      ("filament", "Snapmaker PLA Basic @U1 0.4 nozzle", "fil1.json")]:
    j = flat(sub, name)
    j.pop("inherits", None)
    j["from"] = "system"
    j["name"] = name
    json.dump(j, open(os.path.join(out, fn), "w", encoding="utf-8"), indent=1)
    print(fn, name, "support_type=%s" % j.get("support_type"), "enable_support=%s" % j.get("enable_support"))
