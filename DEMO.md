# DEMO: 2-minute showcase script

**Motive:** the showcase gives about 2 minutes. This file is the exact run sheet: what to say, what to run and what the audience should see, so nothing is improvised and nothing can surprise you on stage.

## The pitch (3 lines)

1. **Problem:** robot code is usually written twice, once for the sim and once for the real robot, and testing on hardware is slow and risky.
2. **What I built:** with Cyberwave digital twins, one Python codebase drives a robot arm and a robot dog. Every motion is verified through an independent client, there's a plain-English control layer, and CI runs a real smoke test against the cloud on every merge.
3. **What's next:** an industry workflow (a robot "gemba walk" inspection in a warehouse or datacenter), and the same code on a real SO-101 through `affect("live")`.

## Before going on stage (5 min earlier)

- [ ] Laptop charged, on the venue Wi-Fi, screen mirroring tested.
- [ ] Chrome: Quickstart Environment open. Open the **⌄ menu next to SIMULATE** and pick **Playground Mode** *before* starting anything: a plain click on SIMULATE tries MuJoCo (billed, and it currently fails). Reloading the page resets it to EDIT, so redo this after any reload.
- [ ] View: zoom out (the − button, top right) so both robots are visible (arm home (−1, 0), dog home (0, 0); rebuild anytime with `python 07_build_scene.py`), and hide the right panel.
- [ ] Terminal: `cd learn-cyberwave && source .venv/bin/activate`, large font.
- [ ] Dry run: `python 02_joints_sweep.py 3` once and confirm 9/9 (this also warms up the controllers). Then `python 03_go2_walk.py` once.
- [ ] Nobody pushes to `main` during the talk (it triggers the CI smoke test, which moves the same arm).
- [ ] Backup: `docs/screenshots/` open in Finder in case the Wi-Fi dies.

## Run sheet

**Rule:** press Enter on each command *as you start that row's line*, and talk over the motion. Measured in the rehearsal (12:58): sweep 30–45 s, say-a-pose about 30 s, Go2 walk about 20 s, so about 95 s of commands inside the 2 minutes.

| Time | Say | Do | They see |
|---|---|---|---|
| 0:00–0:15 | Pitch lines 1 and 2. | Browser on screen. | The scene: SO-101 arm and Go2 dog. |
| 0:15–0:45 | "First, trust. Every joint gets commanded and then checked by a *second* client, because the first one just echoes itself. I found that bug the hard way." | `python 02_joints_sweep.py 3` | The arm sweeps 3 joints (30–45 s, mostly connecting; the full 6-joint run is CI's job); ✓ rows end in **9/9**. |
| 0:45–1:20 | "Now in plain English. Words become an intent, and the intent picks one of 14 poses a human already checked. The AI chooses; it never invents angles." | `python 05_say_a_pose.py "get ready on the left" "grab it" "now lift it" "move to the right and let go" "go home"` | The arm does a pick-and-place. The terminal shows each `understood (grab, left)` line. Point out that "grab it" remembered *left*. |
| 1:20–1:40 | "Same code, different body: a walking robot." | `python 03_go2_walk.py` (click ⌖ on the Go2 first) | The dog walks forward and turns. |
| 1:40–2:00 | Pitch line 3. "Plus CI runs a real smoke test against the cloud on every merge, and it can't start a billed sim or move a real robot." | Show the README "What we achieved" section or the green Actions run. | Screenshots and the green check. |
| ⭐ Optional (+about 35 s) | "And the industry version: a robot gemba walk. The Go2 patrols the datacenter aisle, checks temperature, noise and visuals against real limits, and files a report." | Camera on the blue rack aisle → `python 06_inspection_walk.py`, then open the `reports/…md` it prints | The dog patrols between the racks. The terminal shows ✓ / ! / ✗ per check and **2 issues found** (hot aisle 47.3 °C critical, fan noise warning). |

**When to use the ⭐ row:** if the host gives you more than 2 minutes, or during Q&A ("what's it *for*?"). If you're held to exactly 2 minutes, **swap** it in for the 1:20 Go2 row: it also shows the dog walking, plus a business outcome. It's the strongest close now that the rack aisle exists (`python 07_build_scene.py` rebuilds it if needed). Sensor readings are simulated; say so if asked, because the route, limits and report are real.

## If something breaks

| Symptom | Say / do |
|---|---|
| The arm doesn't move in the browser | "The physics runs in this browser tab." Check that SIMULATE is on **Playground Mode**, then rerun. |
| `Asset ... not found` | `.env` is missing `CYBERWAVE_ENVIRONMENT_ID` (an SDK 0.7.6 bug). Fall back to the screenshots. |
| Wi-Fi is down | Show `docs/screenshots/` 03 → 04 (sweep), 09 → 12 (pick-and-place), 06 → 08 (dog). |
| The first command seems ignored | Normal: the controller is attaching. Rerun; `cw_utils.get_twin` warms up. |
