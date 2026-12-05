"""
08: Thermal view. Give the datacenter racks a heat signature and watch them
through a simulated FLIR thermal camera.
=========================================================================

Motive
------
06 *reports* a hot spot (hot aisle, 47.3 °C), but the numbers are simulated in
Python and nothing in the 3D scene shows it. Real thermal inspection is
visual: a technician (or a robot) points a thermal camera down the aisle and
the overheating rack glows. Cyberwave can simulate that: any twin can carry a
"heat signature" (a fixed surface temperature) that simulated thermal cameras
see. This script makes the scene match the report, so the fault is something
you can *see*, not only read. (Track: hardware / industry. Sensing.)

How it works
------------
1. Needs the scene from 07 (`python 07_build_scene.py`).
2. Every rack gets a normal running temperature; one rack (L1, at 06's
   "Hot aisle, row 1" stop) gets the fault temperature from 06's report.
3. A FLIR AX8 thermal camera twin is placed at the far end of the aisle,
   looking back down it, mounted at about head height.
4. Open the camera's view in the browser (Playground: select the cam →
   thermal_imager panel).

Status (verified 5 Dec, see docs/screenshots/18–19):
- MuJoCo: WORKS. The AX8's thermal_camera streams at ~9 fps: racks glow
  orange against the cool floor, and rack L1 (47.3 °C) burns bright yellow
  next to its 35 °C neighbours. This is the fault from 06, now visible.
- Playground: the feed renders but ignores heat signatures (no difference
  at 35, 47.3 or 80 °C). Use MuJoCo for thermal.
- Camera choice matters: flir/a70 and flir/a50 are Playground-only, and MuJoCo
  refuses them ("No declared simulation camera"). flir/ax8 declares MuJoCo
  support with camera streams (asset field supported_simulation_backends).

Where the setting lives: the SDK has no heat helper. We switched "Heat
signature" on in the editor's Twin properties dialog, read the twin back, and
found `metadata.thermal = {"temperature_c": 60}`. Same trick as colour in 07.

Run:
  python 08_thermal_view.py          # heat up the racks + place the camera
  python 08_thermal_view.py --off    # remove heat signatures and the camera
"""
import argparse

from cw_utils import connect

RACK_PREFIX = "DC rack "
HOT_RACK = "DC rack L1"   # rack at 06's stop B ("Hot aisle, row 1"), where the fault is injected

# Temperatures (°C), surface of the rack as a thermal camera sees it.
# Why these numbers: ASHRAE recommends 18–27 °C *inlet* air; rack exhaust and
# surfaces run about 10 °C warmer, so ~35 °C reads as "healthy, working".
# 47.3 °C is the reading 06 flags as critical, so the scene and report agree.
NORMAL_C = 35.0
HOT_C = 47.3

CAMERA = "flir/ax8"   # thermal camera; the only FLIR in the catalog declared for MuJoCo (a50/a70 are playground-only)
CAMERA_NAME = "DC thermal cam"  # "DC " prefix, so `07 --remove` cleans it up too
# Far end of the aisle (racks sit in columns x = 1..4), facing back toward the
# robots (yaw 180°), 1.6 m up (about head height, like a handheld survey),
# tilted slightly down so the whole rack face fits in frame.
CAMERA_POSE = {"x": 5.5, "y": 0.0, "z": 1.6, "yaw": 180, "pitch": 15}


def set_heat(cw, twin_uuid, temperature_c: float | None) -> None:
    """Set (or clear, with None) a twin's heat signature, keeping its other metadata."""
    raw = cw.twins.get_raw(twin_uuid)
    meta = dict(raw.metadata or {})
    if temperature_c is None:
        meta.pop("thermal", None)
    else:
        meta["thermal"] = {"temperature_c": temperature_c}
    cw.twins.update(str(twin_uuid), metadata=meta)


def main() -> None:
    p = argparse.ArgumentParser(description="Heat up the datacenter racks and add a thermal camera.")
    p.add_argument("--off", action="store_true", help="remove heat signatures and the camera")
    args = p.parse_args()

    cw = connect("playground")
    try:
        twins = cw.twins.list(environment_id=cw.config.environment_id)
        racks = [t for t in twins if (t.name or "").startswith(RACK_PREFIX)]
        if not racks:
            raise SystemExit("No racks found. Run `python 07_build_scene.py` first.")

        for t in sorted(racks, key=lambda t: t.name):
            temp = None if args.off else (HOT_C if t.name == HOT_RACK else NORMAL_C)
            set_heat(cw, t.uuid, temp)
            label = "off" if temp is None else f"{temp:.1f} °C" + ("  ← hot spot" if temp == HOT_C else "")
            print(f"  {t.name:<12} heat {label}")

        if args.off:
            for t in twins:
                if t.name == CAMERA_NAME:
                    cw.twin(twin_id=t.uuid).delete()
                    print(f"  removed {CAMERA_NAME}")
            return

        cam = cw.twin(CAMERA, name=CAMERA_NAME)   # get-or-create by (asset, name)
        pose = CAMERA_POSE
        cam.edit_position(x=pose["x"], y=pose["y"], z=pose["z"])
        cam.edit_rotation(yaw=pose["yaw"], pitch=pose["pitch"])   # degrees
        # Fixed base: a free camera would fall in MuJoCo (the lesson from 07).
        cw.twins.update(str(cam.uuid), fixed_base=True)
        print(f"  placed {CAMERA_NAME} ({CAMERA}) at ({pose['x']}, {pose['y']}, {pose['z']}) facing down the aisle")
        print("\nIn the browser: reload, select the thermal cam and open its camera view.")
    finally:
        cw.disconnect()


if __name__ == "__main__":
    main()
