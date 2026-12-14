"""Write stubs.cfg: a no-op gcode_macro for every command in the G-code that stock
Klipper (with u1_sim.cfg) does not implement. Each stub logs its name, so the run log
lists exactly what was not simulated."""
import re
import sys

KNOWN = {
    "G0", "G1", "G2", "G3", "G4", "G10", "G11", "G17", "G20", "G21", "G28", "G90", "G91", "G92",
    "M18", "M82", "M83", "M84", "M104", "M105", "M106", "M107", "M109", "M112", "M114",
    "M117", "M118", "M140", "M190", "M204", "M220", "M221", "M400",
    "T0", "T1", "T2", "T3",
    "SET_VELOCITY_LIMIT", "ACTIVATE_EXTRUDER", "SET_PRESSURE_ADVANCE", "SET_HEATER_TEMPERATURE",
    "TEMPERATURE_WAIT", "RESPOND", "EXCLUDE_OBJECT_DEFINE", "EXCLUDE_OBJECT_START",
    "EXCLUDE_OBJECT_END", "EXCLUDE_OBJECT", "SET_GCODE_OFFSET", "SET_EXTRUDER_ROTATION_DISTANCE",
    "SYNC_EXTRUDER_MOTION", "SAVE_GCODE_STATE", "RESTORE_GCODE_STATE",
}

def main(gcode_path, out_path):
    seen = []
    with open(gcode_path, encoding="utf-8", errors="replace") as f:
        for line in f:
            line = line.split(";", 1)[0].strip()
            if not line:
                continue
            cmd = line.split()[0].upper()
            if not re.fullmatch(r"[A-Z_][A-Z0-9_]*", cmd) or cmd in KNOWN or cmd in seen:
                continue
            seen.append(cmd)
    with open(out_path, "w", encoding="utf-8") as out:
        for cmd in seen:
            out.write(f"[gcode_macro {cmd}]\ngcode:\n  RESPOND MSG=\"sim: stub {cmd}\"\n\n")
    print("Stubbed (not simulated):", " ".join(seen) or "none")

if __name__ == "__main__":
    main(sys.argv[1], sys.argv[2])
