"""
03: Go2 walk. Can a robot dog move in the free playground?
==========================================================

Motive
------
Arms move *joints*; mobile robots move their *whole body* (locomotion).
The two sources disagree about whether that works in the free playground sim:
the docs say "joint, locomotion and flight commands move the digital twin",
while an SDK 0.7.6 docstring says locomotion raises NotSimulatedError in sim.
This script settles it by experiment: send a walk command, then check whether
the dog's position in the scene actually changed. (Track: hardware. Mobile
robots and the gap between sim and reality.)

How it works
------------
1. Connect in "playground" and get (or create) a Unitree Go2 twin.
2. Record its position from the server (REST, not our local cache).
3. Send move_forward, then turn_left; wait for them to play out.
4. Read the position again and report how far it moved.
   Moved = locomotion works in playground. Didn't move = it doesn't (or only
   animates in the browser view). Either way we learn something.

Run:  python 03_go2_walk.py   (and watch the Quickstart Environment in the browser)
"""
import math
import time

from cyberwave.exceptions import CyberwaveError

from cw_utils import GO2, connect, get_twin

FORWARD_M = 0.5        # metres. A short, visible step (move_forward takes a distance).
TURN_RAD = math.pi / 4 # 45° left. Turn angles are in radians.
WAIT = 4.0             # seconds for each motion to play out before we measure.


def position(twin) -> dict:
    """Ask the server where the twin is right now.

    refresh() re-downloads the twin's record, so we see the cloud's view and not
    a stale local copy (the same "don't trust your own cache" lesson as 02).
    _get_current_position() is a private SDK helper. Fine for learning, but it
    could change in a future SDK version.
    """
    twin.refresh()
    return twin._get_current_position()


cw = connect("playground")
# warmup=False: the warm-up in cw_utils is a joint command, meant for arms.
dog = get_twin(cw, GO2, warmup=False)
print(f"Twin: {dog}  ({type(dog).__name__})")

before = position(dog)
print("Position before:", before)

try:
    # Same call the docs' quickstart uses before driving: it attaches the
    # controller that turns our commands into motion. Wrapped in try because
    # not every twin type/runtime has it.
    try:
        dog.policy.ensure_attached()
        time.sleep(2)
    except (AttributeError, CyberwaveError) as e:
        print("(no policy to attach:", e, ")")

    print(f"move_forward({FORWARD_M} m)")
    dog.move_forward(FORWARD_M)
    time.sleep(WAIT)

    print(f"turn_left({TURN_RAD:.2f} rad = 45°)")
    dog.turn_left(TURN_RAD)
    time.sleep(WAIT)

    after = position(dog)
    print("Position after: ", after)

    # Straight-line distance moved across the floor (x/y; z is height).
    moved = math.hypot(after["x"] - before["x"], after["y"] - before["y"])
    print(f"\nMoved {moved:.3f} m on the floor.")
    if moved > 0.05:
        print("→ Locomotion WORKS in playground (the docs are right).")
    else:
        print("→ Position unchanged: in playground the walk command doesn't move the\n"
              "  twin's stored position. Check the browser view to see if it animates.")
except CyberwaveError as e:
    # e.g. NotSimulatedError, if the SDK docstring was right after all.
    print(f"\nLocomotion refused: {type(e).__name__}: {e}")
finally:
    cw.disconnect()
