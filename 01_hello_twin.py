"""
01: Hello twin. Make a robot arm move in simulation.
=====================================================

Motive
------
The "hello world" of Cyberwave: prove the whole chain works (API key, cloud
environment, digital twin, a command, the twin moves). It's kept fully
self-contained on purpose (no cw_utils) so every step is visible in one file.

Key ideas
---------
- A *twin* is a digital copy of a robot. The same code drives the sim or the
  real robot; only cw.affect(...) changes.
- Joint angles: arm twins default to RADIANS. We always pass degrees= explicitly.

Run:  python 01_hello_twin.py   (then watch it in your Quickstart Environment)
"""
import time

from cyberwave import Cyberwave
from dotenv import load_dotenv

# The SDK reads CYBERWAVE_API_KEY / CYBERWAVE_ENVIRONMENT_ID from environment
# variables but doesn't open .env itself, so load it first. The environment id
# is needed because of an SDK 0.7.6 bug (see cw_utils.connect).
load_dotenv()

cw = Cyberwave()
# Where commands go:
#   "playground"  free kinematic sim (used here)
#   "simulation"  MuJoCo physics, a billed cloud run
#   "live"        the real robot
cw.affect("playground")

# Find the SO-101 in the catalog and get/create its twin in our environment.
arm = cw.twin("the-robot-studio/so101")
print("Twin:", arm)

names = arm.joints.list()          # SO101: ['_1'..'_6'], _1 = shoulder pan, _6 = gripper
print("Joints:", names)

joint = names[0]   # shoulder pan: rotates the whole arm left/right, easy to spot

# Warm-up: the first command can be dropped while Cyberwave attaches the
# twin's controller, so send a harmless one and give it a moment.
arm.joints.set({joint: 0}, degrees=True)
time.sleep(3)

for angle in (20, -20, 0):   # swing right, swing left, come back to centre
    print(f"Setting {joint} -> {angle}°")
    arm.joints.set({joint: angle}, degrees=True)   # ALWAYS pass degrees= explicitly
    time.sleep(1.5)                                 # give the twin time to get there

# Note: this reads our own twin's cache, which joints.set() fills with the
# targets we sent, so it shows what we *asked for*, not proof it moved.
# 02_joints_sweep.py does an honest check with a separate observer client.
state = arm.joints.get(timeout=5)
print("Joint state (rad):", {k: round(v, 3) if isinstance(v, (int, float)) else v for k, v in dict(state).items()})
cw.disconnect()
