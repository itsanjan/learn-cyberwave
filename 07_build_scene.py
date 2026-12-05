"""
07: Build scene. Furnish the empty environment as a datacenter or warehouse.
=============================================================================

Motive
------
An inspection robot patrolling an empty grid tells no story. Real deployments
start with a *site model*: where the racks, walls and pallets are. This script
builds one from catalog assets with plain SDK calls, so the 06 inspection walk
happens inside a recognisable datacenter (or warehouse) instead of a void.
(Track: product / industry. Scene-as-code: the layout is versioned, repeatable
and reviewable like any other code.)

How it works
------------
1. A layout is a list of (name, catalog asset, x, y, yaw). Names start with
   "DC " / "WH " so we can find our own objects later.
2. `cw.twin(asset, name=...)` returns the existing twin with that name if there
   is one, so running the script twice doesn't duplicate anything (idempotent).
3. Each object is placed with edit_position / edit_rotation, the same "edit
   the scene" calls we used to separate the arm from the dog.
4. `--remove` deletes everything this script created (by name prefix) and
   nothing else.

Layout idea: the Go2 stands at x = +0.6 facing +x, and 06 walks a small loop
from there. Two rows of racks flank that aisle at y = ±1.1 m, like a hot/cold
aisle.

Gotcha: object edits (move/rotate) only show in the browser after a page
reload, while new objects appear live. Reloading resets SIMULATE to EDIT, so
re-pick Playground Mode afterwards.

Run:
  python 07_build_scene.py                    # datacenter
  python 07_build_scene.py --site warehouse
  python 07_build_scene.py --remove           # remove what this script built
"""
import argparse

from cw_utils import connect

RACK = "cyberwave/server-rack-42u"
PALLET = "cyberwave/epal"
BOX = "cyberwave/generic-box"

AISLE_Y = 1.1     # metres from the aisle centre line to each rack row
RACK_PITCH = 0.7  # metres between rack centres (a 42U rack is about 0.6 m wide)


def datacenter() -> list[tuple]:
    """Two facing rows of 4 racks (yaw 0 vs 180 so their fronts face the aisle)."""
    items = []
    for i in range(4):
        x = 0.4 + i * RACK_PITCH
        items.append((f"DC rack L{i + 1}", RACK, x, +AISLE_Y, 180))
        items.append((f"DC rack R{i + 1}", RACK, x, -AISLE_Y, 0))
    # No walls: the catalog wall is about 4 m tall and 6 m long and swamped the scene
    # (we tried, see the screenshots). Two rack rows already read as an aisle.
    return items


def warehouse() -> list[tuple]:
    """Pallets in two rows, with boxes on some of them."""
    items = []
    for i in range(4):
        x = 0.4 + i * 0.9
        items.append((f"WH pallet L{i + 1}", PALLET, x, +AISLE_Y, 0))
        items.append((f"WH pallet R{i + 1}", PALLET, x, -AISLE_Y, 0))
        if i % 2 == 0:   # boxes on every other pallet, so it looks used, not staged
            items.append((f"WH box L{i + 1}", BOX, x, +AISLE_Y, 0))
            items.append((f"WH box R{i + 1}", BOX, x, -AISLE_Y, 0))
    return items


SITES = {"datacenter": datacenter, "warehouse": warehouse}
PREFIXES = ("DC ", "WH ")


def build(cw, layout: list[tuple]) -> None:
    for name, asset, x, y, yaw in layout:
        t = cw.twin(asset, name=name)   # get-or-create by (asset, name)
        t.edit_position(x=x, y=y, z=0.0)
        t.edit_rotation(yaw=yaw)        # degrees
        print(f"  placed {name:<16} {asset:<28} at ({x:+.2f}, {y:+.2f}) yaw {yaw}")


def remove(cw) -> None:
    """Delete only twins whose names start with our prefixes. The robots are untouched."""
    env = cw.config.environment_id
    for t in cw.twins.list(environment_id=env):
        if (t.name or "").startswith(PREFIXES):
            cw.twin(twin_id=t.uuid).delete()
            print(f"  removed {t.name}")


def main() -> None:
    p = argparse.ArgumentParser(description="Furnish the environment as a datacenter or warehouse.")
    p.add_argument("--site", choices=SITES, default="datacenter")
    p.add_argument("--remove", action="store_true", help="delete objects created by this script")
    args = p.parse_args()

    cw = connect("playground")
    try:
        if args.remove:
            remove(cw)
        else:
            print(f"Building {args.site} scene:")
            build(cw, SITES[args.site]())
    finally:
        cw.disconnect()


if __name__ == "__main__":
    main()
