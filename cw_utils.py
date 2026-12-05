"""
cw_utils: shared helpers for the Cyberwave workshop scripts
=============================================================

Motive
------
Every script needs the same setup: load the API key, pick sim or live, get a
twin, and dodge the SDK's quirks. Writing that once here keeps each numbered
script short and about *one* idea. It also means a fix (like the environment-id
workaround) only has to be made in one place.

What you'll learn
-----------------
- How a Cyberwave client is created and pointed at a runtime with affect().
- Why twins need a "warm-up" before the first command.
- Why reading back the state you just commanded can lie to you, and how a
  second "observer" client gives an honest reading.

Written for SDK `cyberwave` 0.7.6.
"""
import os
import time
from pathlib import Path

from cyberwave import Cyberwave
from dotenv import load_dotenv

# Catalog "registry IDs": vendor/model, like a package name for a robot.
# cw.twin(<registry id>) finds the robot in the catalog and makes a digital copy.
SO101 = "the-robot-studio/so101"   # 6-joint hobby arm (5 joints + gripper)
GO2 = "unitree/go2"                # quadruped robot dog


def connect(mode: str = "playground") -> Cyberwave:
    """Create a client and choose where commands go.

    mode:
      "playground"  free, lightweight kinematic sim (no physics, no cameras)
      "simulation"  MuJoCo physics in the cloud: BILLED per run, and
                    disconnect() does NOT stop it, so pass duration= if used
      "live"        the real robot. Same code, real motors: be careful.
    """
    # The SDK only reads environment variables; it doesn't open .env itself.
    # Using this file's folder means it works from any working directory.
    load_dotenv(Path(__file__).with_name(".env"))

    # Why this check: in SDK 0.7.6, if no environment is set, twin() creates a
    # "Quickstart Environment", which also sets a workspace_id on the client,
    # and with that set, the public catalog lookups return nothing
    # ("Asset ... not found"). Giving an environment up front skips that path.
    if not os.getenv("CYBERWAVE_ENVIRONMENT_ID"):
        raise SystemExit("Set CYBERWAVE_ENVIRONMENT_ID in .env (see .env.example).")

    # Override without editing code: `CW_MODE=simulation python 02_joints_sweep.py`.
    # Why: we normally stay on the free playground, but when a MuJoCo run is
    # already active (started from the browser) we can point scripts at it.
    # affect("simulation") REUSES an active run instead of starting a new one.
    mode = os.getenv("CW_MODE", mode)

    # CI safety guard. GitHub Actions sets CI=true on every runner.
    # Why: CI runs unattended on every push to main. "simulation" would start a
    # billed MuJoCo run nobody is watching, and "live" would move a real robot
    # with nobody next to it. So in CI, only the free playground is allowed.
    if os.getenv("CI") and mode != "playground":
        raise SystemExit(f"Refusing runtime {mode!r} in CI: only 'playground' is allowed.")

    cw = Cyberwave()      # reads CYBERWAVE_API_KEY / CYBERWAVE_ENVIRONMENT_ID
    cw.affect(mode)       # every later command goes to this runtime
    print(f"[cw_utils] runtime: {mode}")
    return cw


def get_twin(cw: Cyberwave, asset: str = SO101, warmup: bool = True):
    """Get (or create, first time) the twin of `asset` in our environment.

    Why the warm-up: the first time a twin is commanded, Cyberwave attaches a
    "controller policy" to it. Commands sent during that moment can be dropped
    (the SDK even warns about it). Sending a harmless move-to-0° and waiting a
    few seconds means the commands we care about all land.
    """
    twin = cw.twin(asset)  # reuses the existing twin if one is already there
    if warmup and hasattr(twin, "joints"):   # only jointed robots (not e.g. cameras)
        names = twin.joints.list()
        if names:
            # degrees= passed explicitly on purpose: arm twins default to RADIANS.
            twin.joints.set({names[0]: 0.0}, degrees=True)
            time.sleep(3)
    return twin


def read_joints(twin, timeout: float = 5.0) -> dict:
    """Snapshot of joint positions, in radians, as a plain dict.

    Watch out: joints.set() writes its target straight into *this twin's*
    local cache. So on the twin you command, this just returns what you asked
    for, which proves nothing. Read from an observer() twin to verify.
    """
    # joints.get() returns a *live* dict that keeps updating in the background;
    # dict(...) freezes a copy so values don't change while we look at them.
    return dict(twin.joints.get(timeout=timeout))


def observer(twin, mode: str = "playground"):
    """A second, independent client that watches the same twin.

    Why: it has its own cache, filled *only* by messages coming back from
    Cyberwave's MQTT broker (the message bus robots and the cloud talk over).
    If it sees our joint values, they really made the round trip through the
    cloud, not just through our local memory.

    Returns (client, twin). Call client.disconnect() when you're done.
    """
    cw2 = Cyberwave()
    cw2.affect(mode)
    # twin_id= fetches the existing twin directly (no catalog lookup needed).
    return cw2, cw2.twin(twin_id=str(twin.uuid))
