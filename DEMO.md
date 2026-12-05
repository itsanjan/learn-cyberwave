# DEMO: 2-minute showcase script

**Motive:** the showcase gives about 2 minutes. This file is the exact run sheet: what to say, what to run and what the audience should see, so nothing is improvised and nothing can surprise you on stage.

## The pitch (3 lines)

1. **Problem:** robot code is usually written twice, once for the sim and once for the real robot, and testing on hardware is slow and risky.
2. **What I built:** with Cyberwave digital twins, one Python codebase drives a robot arm and a robot dog. Every motion is verified through an independent client, there's a plain-English control layer, and CI runs a real smoke test against the cloud on every merge.
3. **What's next:** an industry workflow (a robot "gemba walk" inspection in a warehouse or datacenter), and the same code on a real SO-101 through `affect("live")`.

## Before going on stage (5 min earlier)

- [ ] Laptop charged, on the venue Wi-Fi, screen mirroring tested.
- [ ] Chrome: Quickstart Environment open, **SIMULATE → engine = Playground Mode** (never MuJoCo). Camera focused on the SO-101 (click the ⌖ next to it).
- [ ] Terminal: `cd learn-cyberwave && source .venv/bin/activate`, large font.
- [ ] Dry run: `python 02_joints_sweep.py` once, and confirm 18/18 (this also warms up the twin's controller).
- [ ] Nobody pushes to `main` during the talk (it triggers the CI smoke test, which moves the same arm).
- [ ] Backup: `docs/screenshots/` open in Finder in case the Wi-Fi dies.

## Run sheet

| Time | Say | Do | They see |
|---|---|---|---|
| 0:00–0:15 | Pitch lines 1 and 2. | Browser on screen. | The scene: SO-101 arm and Go2 dog. |
| 0:15–0:45 | "First, trust. Every joint gets commanded and then checked by a *second* client, because the first one just echoes itself. I found that bug the hard way." | `python 02_joints_sweep.py` | The arm sweeps each joint; the terminal prints ✓ rows ending in **18/18**. |
| 0:45–1:20 | "Now in plain English. Words become an intent, and the intent picks one of 14 poses a human already checked. The AI chooses; it never invents angles." | `python 05_say_a_pose.py "get ready on the left" "grab it" "now lift it" "move to the right and let go" "go home"` | The arm does a pick-and-place. The terminal shows each `understood (grab, left)` line. Point out that "grab it" remembered *left*. |
| 1:20–1:40 | "Same code, different body: a walking robot." | `python 03_go2_walk.py` (click ⌖ on the Go2 first) | The dog walks forward and turns. |
| 1:40–2:00 | Pitch line 3. "Plus CI runs a real smoke test against the cloud on every merge, and it can't start a billed sim or move a real robot." | Show the README "What we achieved" section or the green Actions run. | Screenshots and the green check. |

## If something breaks

| Symptom | Say / do |
|---|---|
| The arm doesn't move in the browser | "The physics runs in this browser tab." Check that SIMULATE is on **Playground Mode**, then rerun. |
| `Asset ... not found` | `.env` is missing `CYBERWAVE_ENVIRONMENT_ID` (an SDK 0.7.6 bug). Fall back to the screenshots. |
| Wi-Fi is down | Show `docs/screenshots/` 03 → 04 (sweep), 09 → 12 (pick-and-place), 06 → 08 (dog). |
| The first command seems ignored | Normal: the controller is attaching. Rerun; `cw_utils.get_twin` warms up. |
