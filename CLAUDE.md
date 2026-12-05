# CLAUDE.md: learn-cyberwave

A hands-on learning repo from the **Build with Cyberwave: Physical AI Workshop** (Pune, 2026-12-05).
The goal is to learn the Cyberwave Python SDK by driving robot digital twins (SO-101 arm, Unitree Go2), practising one small example per track: software, hardware, AI/ML and product.

`SESSION.md` holds the day's plan, cheatsheet, notes and script status. Keep it up to date when a script is finished or a gotcha is found.

## Setup and run

```bash
source .venv/bin/activate          # Python 3.12 (system Python 3.9 is too old)
uv pip install cyberwave python-dotenv
python 02_joints_sweep.py          # run any numbered script from the repo root
```

- Secrets live in `.env` (git-ignored). The committed template is `.env.example`. Never print, log or commit the API key; mask it in any output.
- `.env` needs `CYBERWAVE_API_KEY` **and** `CYBERWAVE_ENVIRONMENT_ID` (see the gotchas below).
- Docs: https://docs.cyberwave.com/overview (index: https://docs.cyberwave.com/llms.txt). The installed SDK source in `.venv/lib/python3.12/site-packages/cyberwave/` is the final authority when the docs and the code disagree.

## Repo layout

- `NN_name.py`: numbered, standalone learning scripts, one idea each (01 hello twin, 02 joint sweep, 03 Go2, 04 live, 05 say-a-pose).
- `cw_utils.py`: shared helpers (`connect`, `get_twin`, `read_joints`, `observer`). New scripts use these. `01` stays self-contained on purpose.
- `SESSION.md`: the plan and notes. `CLAUDE.md`: this file.

## Code style (the user is learning; this matters)

- **Every module starts with a docstring containing a title and a "Motive" section** (why it exists), plus "How it works" or "What you'll learn".
- Comments explain **why** (units, safety, SDK quirks, workarounds), not just what.
- Keep scripts short, linear and readable; prefer clarity over abstraction.
- Name tunable numbers as constants at the top (`ANGLE`, `SETTLE`, `TOL`) with a reason in the comment.

## SDK gotchas (`cyberwave` 0.7.6): verified in this repo

- **Catalog lookup bug:** without `CYBERWAVE_ENVIRONMENT_ID`, `cw.twin("the-robot-studio/so101")` fails with *Asset not found*. Auto-creating the Quickstart Environment sets `workspace_id`, which hides public catalog assets.
- **Units:** arm `joints.set()` defaults to **radians**. Always pass `degrees=True` or `degrees=False` explicitly. Use the dict form: `arm.joints.set({name: 15}, degrees=True)`.
- **Readback lies on the commanding twin:** `joints.set()` writes the target into the local cache. To verify motion, read through a second client (`cw_utils.observer`).
- **First command can be dropped** while the controller policy attaches. Warm up and wait about 3 s (`get_twin` does this).
- SO-101 joints are named `_1`..`_6` (shoulder pan → gripper), not the `shoulder_pan` names used in the docs.
- The SO-101 asset metadata includes named keyframe poses ("starting pose", "ready to grab the center/left", …) and motor specs (Feetech STS3215, gear ratios).
- `load_dotenv()` with no path crashes in stdin/heredoc scripts. Pass a path: `load_dotenv(".env")`.
- Go2 locomotion in sim: the docs say it works in playground, while the SDK docstring says sim raises `NotSimulatedError`. Not yet verified.

## Safety and cost rules

- Default to `cw.affect("playground")` (free). **Don't start `"simulation"` (MuJoCo, billed) without asking the user.** If it's used, always pass `duration=`, because `disconnect()` doesn't stop it.
- `"live"` moves real motors: ask first, use small angles (≤ 15°), one joint at a time, and always return to 0 in a `finally:` block.
- Long runs: scripts take 30–90 s (network + settle waits). Use generous timeouts.

## Workflow notes

- Not a git repo yet. Pushing to GitHub is on the follow-up list; ask before creating a remote or pushing.
- After finishing a script: run it, then update the status table and the "Hands-on learnings / gotchas" section in `SESSION.md`.
