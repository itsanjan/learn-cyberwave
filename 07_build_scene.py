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

Layout: everything snaps to the 1 m floor grid. Arm home (-1, 0), dog home
(0, 0) facing +x down the aisle; two rows of racks (or pallets) in columns
x = 1..4 at y = ±1.5. Solid colours per type: racks blue, pallets amber, boxes
slate. Collision is off on all scenery.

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
ARM = "the-robot-studio/so101"
DOG = "unitree/go2"

# --- Layout rules: everything on the 1 m floor grid, like a real site plan ----
# Why a grid: real facilities are laid out on a floor grid (datacenter tiles are
# 600 mm; warehouse bays are numbered by row and column). Grid positions are easy
# to name ("rack L3"), easy to check by eye, and easy for a robot route to target.
GRID = 1.0       # metres per cell, the same as the editor's floor grid lines
AISLE_Y = 1.5    # rows sit 1.5 cells either side of the aisle centre line → 3 m aisle
COLS = range(1, 5)   # racks/pallets in columns x = 1, 2, 3, 4 (one per cell)

# --- Colours: solid, high-contrast, one colour per object type ---------------
# Why: a viewer (or a manager on a dashboard) should tell object types apart at a
# glance. Blue = IT equipment, amber = pallets/stock, slate = boxes. The robots
# keep their own colours (yellow arm, grey dog), so they stand out from the scenery.
COLOR = {RACK: "#2563EB", PALLET: "#F59E0B", BOX: "#64748B"}

# Robots get a fixed "home" cell too, so every scene starts from the same place.
# The dog stands at the aisle entrance facing +x (down the aisle) for 06's walk.
ROBOT_HOMES = [("arm", ARM, -1 * GRID, 0.0, 0), ("dog", DOG, 0.0, 0.0, 0)]


def datacenter() -> list[tuple]:
    """Two facing rows of 4 racks, one per grid cell; fronts face the aisle (yaw 180 vs 0)."""
    items = []
    for c in COLS:
        items.append((f"DC rack L{c}", RACK, c * GRID, +AISLE_Y, 180, 0.0))
        items.append((f"DC rack R{c}", RACK, c * GRID, -AISLE_Y, 0, 0.0))
    # No walls: the catalog wall is about 4 m tall and 6 m long and swamped the scene.
    return items


def warehouse() -> list[tuple]:
    """Two rows of pallets, one per grid cell, with a box on every other pallet."""
    items = []
    for c in COLS:
        for row, y in (("L", +AISLE_Y), ("R", -AISLE_Y)):
            items.append((f"WH pallet {row}{c}", PALLET, c * GRID, y, 0, 0.0))
            if c % 2 == 1:   # every other pallet loaded, so it looks used, not staged
                # z = 0.144: a Euro pallet is 144 mm tall, so the box sits ON it.
                items.append((f"WH box {row}{c}", BOX, c * GRID, y, 0, 0.144))
    return items


SITES = {"datacenter": datacenter, "warehouse": warehouse}
PREFIXES = ("DC ", "WH ")


def style(cw, twin, color: str) -> None:
    """Solid colour + collision off (via metadata) + fixed base (welded to the floor).

    Why metadata: the SDK has no colour/collision helpers. We set them once in the
    web editor's Twin properties dialog, read the twin back, and found the keys:
    metadata.appearance_override.color and metadata.physics_override.disable_collision.
    Collision off: scenery is visual only, so the robots never snag on it.
    Fixed base: with collision off, nothing holds a free object up, so in MuJoCo
    gravity dropped every rack through the floor ("Simulation diverged … left the
    scene"). Welding scenery to the world is what real site models do anyway.
    (Playground has no gravity on scenery, which is why it looked fine there.)
    """
    raw = cw.twins.get_raw(twin.uuid)
    meta = dict((raw.get("metadata") if isinstance(raw, dict) else raw.metadata) or {})
    meta["appearance_override"] = {**meta.get("appearance_override", {}), "color": color}
    meta["physics_override"] = {**meta.get("physics_override", {}), "disable_collision": True}
    cw.twins.update(str(twin.uuid), metadata=meta, fixed_base=True)


def build(cw, layout: list[tuple]) -> None:
    for label, asset, x, y, yaw in ROBOT_HOMES:   # existing robots: just re-home them
        t = cw.twin(asset)
        t.edit_position(x=x, y=y, z=0.0 if asset == ARM else 0.288)  # Go2 body height
        t.edit_rotation(yaw=yaw)
        print(f"  homed  {label:<16} at ({x:+.1f}, {y:+.1f})")
    for name, asset, x, y, yaw, z in layout:
        t = cw.twin(asset, name=name)   # get-or-create by (asset, name)
        t.edit_position(x=x, y=y, z=z)
        t.edit_rotation(yaw=yaw)        # degrees
        style(cw, t, COLOR[asset])
        print(f"  placed {name:<16} at ({x:+.1f}, {y:+.1f})  {COLOR[asset]}  fixed, no collision")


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
