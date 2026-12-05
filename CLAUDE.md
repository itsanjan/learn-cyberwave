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
- **Playground Mode lives in the browser tab (verified visually, see `docs/screenshots/`):** in the environment page choose SIMULATE → engine **Playground Mode** (free). With that tab open, SDK commands visibly move the twins: the arm sweeps its joints, and the Go2 walks forward and turns. The *server-side* stored position does NOT change (03 measures 0.000 m), because the physics runs in the browser. The EDIT view shows the layout only, not motion.
- **MuJoCo failed to start** for our Quickstart Environment: "failed to initialize simulator: Failed to load environment d7af5b61…" (screenshot 02). Not a credits message. Ask the organizers. The SIMULATE button defaults to MuJoCo, so pick Playground Mode first.
- **Both twins spawn at (0, 0)** and overlap. Moved the arm with `arm.edit_position(x=1.0, y=0, z=0)`.

## Safety and cost rules

- Default to `cw.affect("playground")` (free). **Don't start `"simulation"` (MuJoCo, billed) without asking the user.** If it's used, always pass `duration=`, because `disconnect()` doesn't stop it.
- `"live"` moves real motors: ask first, use small angles (≤ 15°), one joint at a time, and always return to 0 in a `finally:` block.
- Long runs: scripts take 30–90 s (network + settle waits). Use generous timeouts.

## Two-window workflow (builder + maintainer)

The user runs two Claude Code sessions on this repo:
- **Builder** writes and runs the numbered scripts and `cw_utils.py`, and updates `SESSION.md` status and gotchas.
- **Maintainer** works after each stage the builder finishes. It updates `README.md`, the CI workflows (`.github/workflows/`), cleanup and docstring polish, then prepares a branch and a PR for that stage.

Rules:
- **One stage = one PR**, e.g. `stage/02-joints-sweep`. The builder messages the maintainer when a stage is done, with the files touched and what changed.
- **File ownership avoids edit clashes:** the maintainer doesn't change script *logic*. Docstring, comment and formatting edits on finished scripts are fine, and so are renames as long as the maintainer tells the builder. The builder doesn't edit `README.md` or `.github/`.
- **CI has two jobs:**
  - `ci.yml` (every push and PR): lint and compile-check only. No secrets, no API calls.
  - `smoke.yml` (push to `main` plus manual `workflow_dispatch`): runs `02_joints_sweep.py` against Cyberwave in **playground only**, using repo secrets. It fails if any joint check fails (non-zero exit). It runs one at a time (concurrency group) with a timeout of about 5 min.
  - **Never** `simulation` (billed MuJoCo) or `live` (real robot) in CI. `cw_utils.connect()` enforces this when `CI` is set. Don't weaken that guard.
- `.env` must never be staged. Check `git status` before every commit.
- Creating the GitHub repo, pushing and opening PRs are outward-facing: **ask the user first**. Never merge a PR yourself.

## Workflow notes

- Git: remote `github.com/itsanjan/learn-cyberwave` (private). Work happens on `dev`; `main` is the stable branch. The maintainer window owns commits, branches and PRs; ask the user before pushing or opening a PR.
- Lint locally with `uvx ruff check .` (CI runs the same check). Fix imports with `uvx ruff check --select I --fix <file>`.
- After finishing a script: run it, then update the status table and the "Hands-on learnings / gotchas" section in `SESSION.md`.
