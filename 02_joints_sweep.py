"""
02: Joint sweep. Move every SO-101 joint and verify it.
========================================================

Motive
------
01 moved one joint and *assumed* it worked. A real robotics habit is
"command, then verify": move each joint a little, read the state back through
an independent path, and check it matches. This is the same check you'd run
before trusting a robot with a real task, and it doubles as a quick health check
for every joint. (Track: software. Testing and verification.)

How it works
------------
1. Connect in the free "playground" sim and get the SO-101 twin.
2. Open a second "observer" client on the same twin (see cw_utils.observer:
   the commanding twin's own cache just echoes our commands).
3. For each joint: go to +15°, -15°, 0°; after each move, read the joint
   through the observer and compare it to the target within a tolerance.
4. Always put every joint back to 0° at the end, even if something crashed.
5. Exit 0 only if every check passed. This makes the script usable as the
   CI smoke test (see .github/workflows/).

Run:  python 02_joints_sweep.py
"""
import math
import sys
import time

from cw_utils import connect, get_twin, observer, read_joints

# Tunables, named so the numbers in the loop explain themselves.
ANGLE = 15      # degrees. Small on purpose: the same script must be safe on a real arm.
SETTLE = 1.5    # seconds to wait after each command so the twin can get there.
TOL = 2.0       # degrees of error allowed. Real motors never hit a target exactly.
CHECK_TIMEOUT = 5.0   # seconds to keep re-reading one check before calling it a failure.

cw = connect("playground")
arm = get_twin(cw)
names = arm.joints.list()   # SO-101: ['_1'..'_6'] = shoulder pan ... gripper

# Optional first argument = how many joints to sweep: `python 02_joints_sweep.py 3`.
# Why: the full 6-joint sweep takes about 45 s, too long for a 30 s demo slot.
# CI runs it with no argument, so the full sweep is still tested there.
if len(sys.argv) > 1:
    names = names[: int(sys.argv[1])]
print(f"Twin: {arm}\nJoints: {names}\n")

# Independent reader (see module docstring, step 2).
cw_obs, watch = observer(arm)
read_joints(watch)  # first read starts its MQTT listener, so later reads are fresh

# Handshake: send a harmless "marker" command, then wait until the observer
# actually sees it arrive. Why: right after connecting, the observer can miss the
# first update. Rehearsal runs then failed the very first check (17/18, 8/9),
# and retrying didn't help because it kept reading the same stale copy.
# Proving the round trip works BEFORE testing makes the test itself trustworthy.
MARKER = 1.0   # degrees: tiny and harmless, but different from 0 so we can see it arrive
arm.joints.set({names[0]: MARKER}, degrees=True)
for _ in range(20):                       # up to about 10 s
    if abs(math.degrees(read_joints(watch).get(names[0], 0.0)) - MARKER) < 0.5:
        break
    time.sleep(0.5)
else:
    print("warning: observer never saw the handshake; results may be unreliable")
arm.joints.set({names[0]: 0}, degrees=True)
time.sleep(SETTLE)

rows = []  # (joint, target°, measured°, ok) for the summary
try:
    for name in names:
        for target in (ANGLE, -ANGLE, 0):
            # A dict {joint: value} is the documented form; degrees=True because
            # arm twins default to radians (we once sent 20 rad by accident).
            arm.joints.set({name: target}, degrees=True)
            time.sleep(SETTLE)

            # State is reported in radians; convert to compare with our target.
            # NaN = joint missing from the reading (it then fails the check).
            # The observer's copy arrives over the network and can lag a moment,
            # so a single read is not enough. Poll until the reading matches or CHECK_TIMEOUT runs out. Why: a fixed
            # number of quick retries gave the observer ~1.5 s to catch up, and CI
            # still saw a stale 0° on some joints. A time budget lets slow updates
            # land, and a passing check still returns as soon as it matches.
            deadline = time.monotonic() + CHECK_TIMEOUT
            while True:
                actual = math.degrees(read_joints(watch).get(name, float("nan")))
                ok = abs(actual - target) <= TOL
                if ok or time.monotonic() >= deadline:
                    break
                time.sleep(0.5)
            rows.append((name, target, actual, ok))
            print(f"  {name:>4}  target {target:+4d}°  read {actual:+7.2f}°  {'✓' if ok else '✗'}")
finally:
    # finally = runs even on Ctrl+C or an error, so the arm never stays bent.
    for name in names:
        arm.joints.set({name: 0}, degrees=True)
    cw.disconnect()
    cw_obs.disconnect()

passed = sum(r[3] for r in rows)   # True counts as 1
expected = len(names) * 3          # 3 targets per joint
print(f"\n{passed}/{expected} readbacks within ±{TOL}° (seen by an independent client via MQTT)")

# Exit code = the verdict. Why: this script doubles as the CI smoke test.
# A non-zero exit makes the GitHub Actions job go red; printing ✗ alone wouldn't.
# Comparing to `expected` (not len(rows)) also catches a sweep that stopped early.
if passed != expected:
    raise SystemExit(1)
