# learn-cyberwave

**📖 [Project overview → docs/OVERVIEW.md](docs/OVERVIEW.md)**

Learning repo for the [Cyberwave](https://cyberwave.com) Physical AI workshop (Pune, 2026-12-05). Each numbered script adds one idea on top of the last: a robot arm and a quadruped, controlled from Python as a digital twin. The same code is meant to drive a simulated twin and a real robot.

## What we achieved

| Pick-and-place (`05_say_a_pose`) | Go2 walking (`03_go2_walk`) |
|---|---|
| ![Arm doing pick-and-place](docs/gifs/so101_say_a_pose.gif) | ![Go2 walking forward and turning](docs/gifs/go2_walk.gif) |
| The arm runs a pick-and-place sequence from plain English | The Go2 walks forward, then turns, in browser Playground Mode |

| Before | After |
|---|---|
| ![Sweep starting](docs/screenshots/03_sweep_playground_before.jpg) | ![Shoulder pan moved](docs/screenshots/04_sweep_playground_shoulder_pan_moved.jpg) |
| `02_joints_sweep`: arm at rest | `02_joints_sweep`: shoulder pan rotated, 18/18 joint readbacks within ±2° (all 6 joints at ±15°) |

| Before | After |
|---|---|
| ![Go2 before walk](docs/screenshots/06_go2_before_walk.jpg) | ![Go2 after move forward](docs/screenshots/07_go2_after_move_forward.jpg) |
| `03_go2_walk`: Go2 at start | `03_go2_walk`: Go2 walks forward in browser Playground Mode (server-side position unchanged) |

| Scene setup | Known issue |
|---|---|
| ![Arm moved out of the dog](docs/screenshots/01_so101_arm_edit_mode.jpg) | ![MuJoCo failed to load](docs/screenshots/02_mujoco_failed_to_load_env.jpg) |
| `01_hello_twin`: arm moved to x = 1, clear of the dog | MuJoCo run fails to load the Quickstart Environment (see [`SESSION.md`](SESSION.md)) |

| Pick-and-place | |
|---|---|
| ![Pick-and-place step 1](docs/screenshots/09_say_pose_seq1.jpg) | ![Pick-and-place step 2](docs/screenshots/10_say_pose_seq2.jpg) |
| `05_say_a_pose`: step 1 | `05_say_a_pose`: step 2, arm moves to the next keyframe |

| Inspection walk | |
|---|---|
| ![Inspection walk, later stop](docs/screenshots/15_inspection_walk_later_stop.jpg) | |
| `06_inspection_walk`: Go2 at a later stop on the route. Sample report: [`docs/sample_inspection_report.md`](docs/sample_inspection_report.md) | |

## Setup

Requires Python 3.10+ (the Cyberwave SDK does not support 3.9).

```bash
uv venv --python 3.12
source .venv/bin/activate
uv pip install cyberwave python-dotenv
cp .env.example .env   # then fill in your values
```

In `.env`:

- `CYBERWAVE_API_KEY`: create one under **Profile → API Tokens** on cyberwave.com.
- `CYBERWAVE_ENVIRONMENT_ID`: the UUID of an environment on cyberwave.com. Needed with SDK 0.7.6 (upstream bug: [cyberwave-python#47](https://github.com/cyberwave-os/cyberwave-python/issues/47), fix in progress: [#43](https://github.com/cyberwave-os/cyberwave-python/pull/43)).
- `CYBERWAVE_WORKSPACE_ID`: only if your token covers more than one workspace.

Never commit `.env`. It is in `.gitignore`.

## Scripts

| File | Title | Motive |
|---|---|---|
| `01_hello_twin.py` | Hello twin | Prove the whole chain works: key, environment, twin, one command, the arm moves |
| `02_joints_sweep.py` | Joint sweep | "Command, then verify": move every joint and read it back through an independent observer |
| `03_go2_walk.py` | Go2 walk | Can a robot dog move in the free playground? Settle the docs-vs-SDK question by experiment |
| `05_say_a_pose.py` | Say a pose | Plain English to arm motion: words → intent → a known safe pose → motion. The same pipeline as an LLM robot agent, with keyword rules standing in for the LLM |
| `06_inspection_walk.py` | Inspection walk | A robot "gemba walk": the Go2 checks 4 stops with noise, visual and temperature sensors and writes a report. Runs with `--dry-run` and no API |
| `07_build_scene.py` | Build scene | Furnish the empty environment as a datacenter (server racks) or warehouse (pallets and boxes). Idempotent; `--remove` deletes only what it created |
| `08_thermal_view.py` | Thermal view | Give the racks a heat signature and watch them through a simulated FLIR thermal camera. Works in MuJoCo only. `--off` reverts |
| `cw_utils.py` | Shared helpers | Setup and SDK workarounds in one place, imported by the numbered scripts |

Scripts with a number are run directly, e.g. `python 02_joints_sweep.py`. The 2-minute showcase run sheet and pitch are in [`DEMO.md`](DEMO.md).

Screenshots of each example running in the Cyberwave web app are in [`docs/`](docs/README.md).

## Safety

- The default runtime is `playground`, a free lightweight sim.
- `simulation` starts a billable MuJoCo cloud run.
- `live` drives the real robot and its motors. Only use it with the robot in front of you and a clear workspace.

## Notes

- SDK 0.7.6 gotchas and the workshop log are in [`SESSION.md`](SESSION.md). Repo conventions for contributors are in [`CLAUDE.md`](CLAUDE.md).
- Arm twins take joint angles in **radians** by default. Always pass `degrees=True` or `degrees=False`.
- SO-101 joints are `_1` to `_6`: `_1` is shoulder pan, `_6` is the gripper.

## CI

Two workflows run on this repo:

- **Lint** (`.github/workflows/ci.yml`): `ruff check` and a compile check on every push and pull request. No secrets.
- **Smoke test** (`.github/workflows/smoke.yml`): runs `02_joints_sweep.py` against the real Cyberwave API in the free playground sim. It runs on pushes to `main` and on manual trigger only, never on PRs or `dev`. It uses the repo secrets, and `CW_MODE` is pinned to `playground`, so it can't start a billed MuJoCo run or move a real robot.

## Resources

- Docs: https://docs.cyberwave.com
- Python SDK: https://github.com/cyberwave-os/cyberwave-python
