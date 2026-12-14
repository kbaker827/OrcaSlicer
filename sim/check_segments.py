"""Check which tool prints each 10 mm segment of the painted test bar.

The bar is 60 mm long in X, six segments painted with source filaments 1..6. The
expected U1 tool per segment is passed as a comma list, e.g. "0,0,1,0,2,3".
Only extrusion moves of the object itself are counted (prime/wipe tower, skirt and
brim are skipped); moves whose midpoint lies within MARGIN of a segment boundary are
ignored because painted boundaries are not exact."""
import math
import re
import sys
from collections import defaultdict

SEG_LEN = 10.0
MARGIN = 0.8
SKIP_FEATURES = ("tower", "skirt", "brim", "purge", "flush")
WORD = re.compile(r"([A-Z])(-?\d*\.?\d+)")

def parse_moves(path):
    tool, absolute_e, absolute_xy = 0, False, True
    x = y = e = 0.0
    feature = ""
    tools_seen = []
    moves = []  # (x0, y0, x1, y1, de, tool)
    with open(path, encoding="utf-8", errors="replace") as f:
        for raw in f:
            comment = raw.split(";", 1)[1].strip() if ";" in raw else ""
            if comment.upper().startswith(("FEATURE:", "TYPE:")):
                feature = comment.split(":", 1)[1].strip().lower()
            line = raw.split(";", 1)[0].strip().upper()
            if not line:
                continue
            cmd = line.split()[0]
            if re.fullmatch(r"T\d+", cmd):
                tool = int(cmd[1:])
                tools_seen.append(tool)
            elif cmd == "M82":
                absolute_e = True
            elif cmd == "M83":
                absolute_e = False
            elif cmd == "G90":
                absolute_xy = True
            elif cmd == "G91":
                absolute_xy = False
            elif cmd == "G92":
                for k, v in WORD.findall(line[3:]):
                    if k == "E":
                        e = float(v)
            elif cmd in ("G0", "G1", "G2", "G3"):
                p = dict(WORD.findall(line[len(cmd):]))
                nx = float(p["X"]) + (0 if absolute_xy else x) if "X" in p else x
                ny = float(p["Y"]) + (0 if absolute_xy else y) if "Y" in p else y
                de = 0.0
                if "E" in p:
                    ev = float(p["E"])
                    de = ev - e if absolute_e else ev
                    e = ev if absolute_e else e + ev
                if de > 0 and (nx != x or ny != y) and not any(s in feature for s in SKIP_FEATURES):
                    moves.append((x, y, nx, ny, de, tool))
                x, y = nx, ny
    return moves, tools_seen

def main(path, expected_csv):
    expected = [int(t) for t in expected_csv.split(",")]
    moves, tools_seen = parse_moves(path)
    if not moves:
        print("FAIL: no object extrusion moves found")
        return 1
    min_x = min(min(m[0], m[2]) for m in moves)
    max_x = max(max(m[0], m[2]) for m in moves)
    print(f"Object X extent {min_x:.2f} .. {max_x:.2f} ({max_x - min_x:.2f} mm)")
    print(f"Tool changes in file: {len(tools_seen)}; tools used: {sorted(set(tools_seen))}")
    per_seg = defaultdict(lambda: defaultdict(float))
    for x0, y0, x1, y1, de, tool in moves:
        mx = (x0 + x1) / 2 - min_x
        seg = int(mx // SEG_LEN)
        off = mx - seg * SEG_LEN
        if off < MARGIN or off > SEG_LEN - MARGIN or not 0 <= seg < len(expected):
            continue
        per_seg[seg][tool] += de
    ok = True
    print("segment | source filament | expected tool | extrusion share by tool")
    for seg, want in enumerate(expected):
        total = sum(per_seg[seg].values())
        shares = {t: v / total for t, v in sorted(per_seg[seg].items())} if total else {}
        share_txt = ", ".join(f"T{t} {s:.1%}" for t, s in shares.items()) or "none"
        good = shares.get(want, 0.0) >= 0.95
        ok &= good
        print(f"{seg} | {seg + 1} | T{want} | {share_txt} | {'OK' if good else 'WRONG'}")
    print("PASS" if ok else "FAIL")
    return 0 if ok else 1

if __name__ == "__main__":
    sys.exit(main(sys.argv[1], sys.argv[2]))
