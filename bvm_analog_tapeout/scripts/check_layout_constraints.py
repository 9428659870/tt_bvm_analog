#!/usr/bin/env python3
"""Validate analog/tt_analog_top/floorplan.yaml and all analog/<block>/layout/constraints.yaml."""
import sys
from pathlib import Path

try:
    import yaml
except ImportError:
    sys.exit("PyYAML not installed. Run with ~/eda-venv/bin/python3 scripts/check_layout_constraints.py")

WS = Path(__file__).resolve().parents[1]
TOP_FP = WS / "analog" / "tt_analog_top" / "floorplan.yaml"


def boxes_overlap(a, b, tol=1e-6):
    ax1, ay1, ax2, ay2 = a
    bx1, by1, bx2, by2 = b
    return (ax1 < bx2 - tol) and (ax2 > bx1 + tol) and (ay1 < by2 - tol) and (ay2 > by1 + tol)


def main() -> int:
    if not TOP_FP.is_file():
        print(f"[FAIL] Missing top floorplan: {TOP_FP}")
        return 1

    fp = yaml.safe_load(TOP_FP.read_text(encoding="utf-8"))
    die_w = float(fp["tile"]["width_um"])
    die_h = float(fp["tile"]["height_um"])
    ux1, ux2 = fp["power_grid"]["usable_x_range_um"]

    errors = []
    active_boxes = {}

    # Register dig_top macro box
    dig = fp["macros"]["dig_top"]
    dx, dy = dig["origin_um"]
    active_boxes["dig_top"] = (dx, dy, dx + dig["width_um"], dy + dig["height_um"])

    print("=" * 72)
    print(f"  BVM Analog Layout Constraint Checker ({die_w} x {die_h} um)")
    print("=" * 72)

    for bname, bspec in fp["blocks"].items():
        ldir = WS / bspec["layout_dir"]
        cfile = ldir / "constraints.yaml"
        if not cfile.is_file():
            errors.append(f"{bname}: missing {cfile.relative_to(WS)}")
            print(f"  [FAIL] {bname:<14} missing constraints.yaml")
            continue

        cfg = yaml.safe_load(cfile.read_text(encoding="utf-8"))
        block_errs = []

        # 1. Check inheritance link
        if cfg.get("inherits") != "../../tt_analog_top/floorplan.yaml":
            block_errs.append("inherits must point to ../../tt_analog_top/floorplan.yaml")

        # 2. Check area & origin match top floorplan
        area = cfg["area"]
        if area["origin_in_top_um"] != bspec["origin_um"]:
            block_errs.append(f"origin {area['origin_in_top_um']} != top {bspec['origin_um']}")
        if abs(float(area["width_um"]) - float(bspec["width_um"])) > 1e-3:
            block_errs.append(f"width {area['width_um']} != top {bspec['width_um']}")
        if abs(float(area["height_um"]) - float(bspec["height_um"])) > 1e-3:
            block_errs.append(f"height {area['height_um']} != top {bspec['height_um']}")

        # 3. Check power grid inheritance
        pg = cfg.get("power_grid", {})
        if not pg.get("inherit_from_top", False):
            block_errs.append("power_grid.inherit_from_top must be true")

        # 4. Check all pins lie inside block bounding box
        w, h = float(area["width_um"]), float(area["height_um"])
        for pname, pinfo in cfg.get("pins", {}).items():
            px, py = pinfo["pos_um"]
            if not (0.0 <= px <= w and 0.0 <= py <= h):
                block_errs.append(f"pin {pname} at ({px}, {py}) outside [0..{w}, 0..{h}]")

        # 5. Check active block fits inside die and power-rail keepout
        if bspec["status"] == "active":
            ox, oy = bspec["origin_um"]
            box = (ox, oy, ox + w, oy + h)
            if ox < ux1 or (ox + w) > ux2 or oy < 0.0 or (oy + h) > die_h:
                block_errs.append(f"box {box} violates usable die x=[{ux1},{ux2}], y=[0,{die_h}]")
            active_boxes[bname] = box

        # 6. Check .mag layout files present (warn-only if --schema-only)
        if "--schema-only" not in sys.argv:
            for mag in cfg["block"].get("layout_files", []):
                if not (ldir / mag).is_file():
                    block_errs.append(f"missing layout file {bspec['layout_dir']}/{mag}")

        if block_errs:
            errors.extend(f"{bname}: {e}" for e in block_errs)
            print(f"  [FAIL] {bname:<14} ({len(block_errs)} issues: {block_errs[0]})")
        else:
            ox, oy = bspec["origin_um"]
            print(f"  [PASS] {bname:<14} {w:5.1f} x {h:4.1f} um @ ({ox:5.1f}, {oy:5.1f})  [{bspec['status']}]")

    # 7. Pairwise overlap check across all active blocks + dig_top
    names = list(active_boxes.keys())
    for i in range(len(names)):
        for j in range(i + 1, len(names)):
            a, b = names[i], names[j]
            if boxes_overlap(active_boxes[a], active_boxes[b]):
                errors.append(f"OVERLAP between {a} {active_boxes[a]} and {b} {active_boxes[b]}")

    print("=" * 72)
    if errors:
        print(f"  RESULT: FAIL ({len(errors)} error(s))")
        for e in errors:
            print("   -", e)
        return 1
    print(f"  RESULT: PASS (all {len(fp['blocks'])} blocks verified, 0 overlaps)")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
