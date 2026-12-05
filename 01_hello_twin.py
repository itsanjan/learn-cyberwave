"""01: create an SO101 arm twin and move one joint in the lightweight sim."""
import time
from dotenv import load_dotenv
from cyberwave import Cyberwave

load_dotenv()  # reads CYBERWAVE_API_KEY + CYBERWAVE_ENVIRONMENT_ID from .env

cw = Cyberwave()
# "playground" = lightweight kinematic sim (no cloud instance to start).
# "simulation" starts a billable MuJoCo cloud run; "live" drives the real robot.
cw.affect("playground")

arm = cw.twin("the-robot-studio/so101")
print("Twin:", arm)

names = arm.joints.list()          # SO101: ['_1'..'_6'], _1 = shoulder pan, _6 = gripper
print("Joints:", names)

joint = names[0]
# Warm-up: the first command can be dropped while the controller attaches.
arm.joints.set({joint: 0}, degrees=True)
time.sleep(3)

for angle in (20, -20, 0):
    print(f"Setting {joint} -> {angle}°")
    arm.joints.set({joint: angle}, degrees=True)   # ALWAYS pass degrees= explicitly
    time.sleep(1.5)

state = arm.joints.get(timeout=5)
print("Joint state (rad):", {k: round(v, 3) if isinstance(v, (int, float)) else v for k, v in dict(state).items()})
cw.disconnect()
