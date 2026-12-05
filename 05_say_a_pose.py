"""
05: Say a pose. Plain English to robot arm motion.
==================================================

Motive
------
The core pattern behind "LLM robot agents" is not magic. It's a pipeline:
    words  →  intent  →  a known, safe action  →  motion
This script builds that pipeline with the simplest possible "understanding"
(keyword rules), so every step is visible. Later, only the `understand()` step
gets swapped for an LLM; the safe action library and the motion stay the same.
(Track: AI/ML. Natural language to action, with grounding in a fixed set of poses.)

How it works
------------
1. Action library: the SO-101's catalog entry ships named keyframe poses
   ("ready to grab the center/left", "release center/half", …). We load them.
2. Understanding: `understand(text)` turns *any* text into an (action, side)
   intent, e.g. "pick up the thing on the left" → ("grab", "left").
   The SAME function labels the pose names, so matching is a dict lookup.
3. Motion: move to the chosen pose *smoothly* (small interpolated steps), not
   in one jump. Real arms jerk and overshoot on big jumps.

Why a fixed pose library instead of letting the AI output joint angles?
Grounding and safety: the model can only *choose* among poses a human already
checked. It can't invent an angle that breaks the arm. This is the same idea as
giving an LLM "tools" instead of raw control.

Run:
  python 05_say_a_pose.py                      # interactive: type commands
  python 05_say_a_pose.py "get ready on the left" "grab it" "let go"   # scripted
Commands: any sentence, or `list`, or `quit`.
"""
import re
import sys
import time

from cw_utils import SO101, connect, get_twin

STEPS = 12        # interpolation steps per move. More = smoother but slower.
STEP_DT = 0.15    # seconds between steps → each move takes about 1.8 s.

# ---------------------------------------------------------------- understanding
# Word lists → intent. Order matters: the first match wins, so the more specific
# words come first ("ready to grab" must beat "grab"; "grabbed" must beat "grab").
ACTIONS = [
    ("ready",   r"\bready\b|\bprepare\b|\bget set\b|\bhover\b|\baim\b"),
    ("release", r"\brelease\b|\bdrop\b|\blet go\b|\bput (it )?down\b|\bopen\b"),
    ("grabbed", r"\bgrabbed\b|\bholding\b|\bcarry\b|\blift\b|\bhold\b"),
    ("grab",    r"\bgrab\b|\bpick\b|\bgrip\b|\bclose\b|\btake\b"),
    ("zero",    r"\bzero\b|\bhome\b|\breset\b|\bstraight\b"),
    ("start",   r"\bstart(ing)?\b|\brest\b|\bpark\b|\bsleep\b"),
]
SIDES = [
    ("left",   r"\bleft\b"),
    ("right",  r"\bright\d*\b"),   # \d* because one pose is named "right2"
    ("center", r"\bcent(er|re)\b|\bhalf\b|\bmiddle\b|\bfront\b|\bahead\b"),
]


def understand(text: str) -> tuple[str | None, str | None]:
    """Text → (action, side). THIS is the function an LLM would replace.

    Returns None for whatever isn't mentioned. "grab it" gives ("grab", None);
    the caller decides what a missing side means (see `handle`: it reuses the
    side from the conversation so far).
    """
    t = text.lower().replace("/", " ")   # "center/left" → "center left"
    action = next((a for a, pat in ACTIONS if re.search(pat, t)), None)
    # Left/right are checked before center, since names like "center/left" mean "left".
    side = next((s for s, pat in SIDES if re.search(pat, t)), None)
    return action, side


# ---------------------------------------------------------------- pose library
def load_poses() -> dict[tuple[str, str], tuple[str, dict]]:
    """Read the SO-101's keyframes from the catalog into {(action, side): (name, joints)}."""
    from cyberwave import Cyberwave  # local import: only needed here

    asset = Cyberwave().assets.get_by_registry_id(SO101)
    poses = {}
    for kf in asset.metadata.get("keyframes", []):
        # Older keyframes use joint keys "_1".."_6" and newer ones "1".."6".
        # The twin only knows "_1".."_6", so normalise.
        joints = {f"_{k.lstrip('_')}": float(v) for k, v in kf["jointAngles"].items()}
        action, side = understand(kf["name"])
        # setdefault keeps the FIRST pose per intent. The catalog has a few
        # near-duplicates; the first ones are the documented, described poses.
        # Poses with no side ("Zero Pose", "starting pose") are filed under center.
        if action:
            poses.setdefault((action, side or "center"), (kf["name"], joints))
    return poses


# ---------------------------------------------------------------- motion
def move_smoothly(arm, start: dict, target: dict) -> dict:
    """Linear interpolation from start to target, in STEPS small moves.

    Keyframes are stored in RADIANS, so degrees=False (explicit, as always).
    Returns the new pose so the caller can track where the arm is.
    """
    for i in range(1, STEPS + 1):
        f = i / STEPS   # fraction of the way there: 1/12, 2/12, …, 1
        step = {j: start.get(j, 0.0) + f * (target[j] - start.get(j, 0.0)) for j in target}
        arm.joints.set(step, degrees=False)
        time.sleep(STEP_DT)
    return dict(target)


# Conversation memory: the last side mentioned. Why: after "get ready on the
# LEFT", a human saying "grab it" still means the left. Without this, "grab it"
# went to the center (a real bug we hit on the first run). This one variable is
# a tiny version of what a chat LLM does with its whole conversation history.
context = {"side": "center"}


def handle(text: str, arm, poses, current: dict) -> dict:
    """One command → (maybe) one move. Returns the arm's new pose."""
    if text.strip().lower() == "list":
        for (a, s), (name, _) in sorted(poses.items()):
            print(f"   {a:>8} / {s:<6}  ←  {name!r}")
        return current

    action, side = understand(text)
    if action is None:
        print("   🤔 no action word found. Try: ready / grab / grabbed / release / home / start, or `list`.")
        return current
    if side is None:
        side = context["side"]          # not mentioned → reuse it from the conversation
    else:
        context["side"] = side          # mentioned → remember it for next time

    # Fallback: if this action has no pose for that side, use center.
    # Example: "zero" and "start" only exist without a side.
    key = (action, side) if (action, side) in poses else (action, "center")
    if key not in poses:
        print(f"   🤷 understood ({action}, {side}), but there's no such pose. Type `list`.")
        return current

    name, joints = poses[key]
    print(f"   → understood ({action}, {side})  →  pose {name!r}")
    return move_smoothly(arm, current, joints)


def main() -> None:
    cw = connect("playground")
    try:
        arm = get_twin(cw)
        poses = load_poses()
        print(f"Loaded {len(poses)} poses. Type a sentence, `list`, or `quit`.\n")

        # We track the pose ourselves (starting at zero) instead of reading it back:
        # the commanding twin's cache only echoes our own commands anyway (see 02).
        current = {j: 0.0 for j in arm.joints.list()}

        scripted = sys.argv[1:]   # command-line sentences = non-interactive demo/test
        commands = iter(scripted) if scripted else iter(lambda: input("you> "), None)
        for text in commands:
            if scripted:
                print(f"you> {text}")
            if text.strip().lower() in {"quit", "exit", "q"}:
                break
            current = handle(text, arm, poses, current)
            if scripted:
                time.sleep(1.0)   # pause between scripted moves so it's visible
    except (KeyboardInterrupt, EOFError):
        print()
    finally:
        cw.disconnect()


if __name__ == "__main__":
    main()
