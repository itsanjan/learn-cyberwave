# Build with Cyberwave: The Physical AI Workshop

**Date:** 2026-12-05 · 10:00 AM – 4:00 PM (runs until 4 PM)
**Venue:** Technogise, Orville Business Port, Office 411, 4th Floor, Viman Nagar, Pune
**Hosts:** Aditya Bisht & Khushi Sharma (Cyberwave Pune Chapter)
**Event page:** https://luma.com/ez2m2zaa

---

## Agenda

| Time | Session | My focus |
|---|---|---|
| 10:00 – 10:10 | Welcome & introduction | |
| 10:10 – 10:30 | Introduction to Cyberwave | Concepts, take notes |
| 10:30 – 11:30 | Exploring Cyberwave & Physical AI | Live sim demo, ask questions |
| 11:30 – 1:00 | **Hands-on: build your first robot** | Get a twin moving |
| 1:00 – 1:30 | Lunch | |
| 1:30 – 2:30 | **Open build & showcases** | Ship a small demo |
| 2:30 – 3:00 | Closing & networking | Builders Program apply desk |

---

## Plan of action (from 11:45)

Theme: **one small example per skill track** (AI/ML · software · hardware · product). Each one fits in 15–30 min and leaves a working script plus one note.

| Time | Track | Do | Done when |
|---|---|---|---|
| 11:45 – 12:15 | 🧑‍💻 Software | `cw_utils.py` (shared connect/twin helper) + `02_joints_sweep.py`: sweep each joint ±15°, read the state back, log a table | All 6 joints move, and the readback matches the commands |
| 12:15 – 12:40 | 🔌 Hardware | `03_go2_walk.py` in playground (settle docs vs SDK). Look at the SO-101 motor specs (Feetech STS3215, gear ratios, torque limits) in the asset metadata | Go2 moves *or* the error is documented. 3 hardware facts noted |
| 12:40 – 1:00 | 🔌 Hardware | Ask the hosts about a real robot / remote lab → `04_live.py` = same sweep with `affect("live")`, small angles only | A real arm moves, or the blocker is noted |
| 1:00 – 1:30 | Lunch | Talk to people: what are they building? | 2–3 contacts noted |
| 1:30 – 2:05 | 🤖 AI/ML | `05_say_a_pose.py`: text command → named SO-101 keyframe pose ("ready to grab left", "starting pose"…). Start with keyword matching; upgrade to an LLM if time | Typing a sentence moves the arm to the right pose |
| 2:05 – 2:25 | 📈 Product | Combine into a **2-min demo**: sweep → say-a-pose → (live if available). Write a 3-line pitch: problem, what I built, what next | Demo runs end-to-end twice in a row |
| 2:25 – 2:30 | Showcase | Present | |
| 2:30 – 3:00 | Networking | Builders Program desk. Ask about the SDK bug and the docs gaps | Applied, or I know how to apply |
| Evening | 📈 Product | Push repo to GitHub, write a short post: "what I learned building with physical AI" | Link posted |

**Rules for the day**
- Playground only. **No MuJoCo** unless a feature needs it (cameras), and then always pass `duration=` (it bills credits and `disconnect()` doesn't stop it).
- Always pass `degrees=` explicitly. Live robot: angles ≤ 15° and one joint at a time.
- If something blocks for more than 10 min: note it, ask a host, move on.

**Skills shown by each example (for CV / post)**
- Software: SDK integration, MQTT-based control, reusable helpers, debugging a library bug (the workspace-scoping issue).
- Hardware: servo specs, joint limits, sim-to-real safety, live vs simulated runtimes.
- AI/ML: natural language → robot action mapping (the base pattern behind LLM robot agents).
- Product: scoping a 2-minute demo, pitching it, writing up and shipping it publicly.

---

## Setup checklist

- [x] Sign up: https://cyberwave.com/signup
- [ ] Join Discord: https://discord.gg/dfGhNrawyF
- [x] Create API key: **Profile → API Tokens**
- [x] Python env (system Python is 3.9.6; the SDK needs 3.10+):
  ```bash
  uv venv --python 3.12
  source .venv/bin/activate
  uv pip install cyberwave python-dotenv
  ```
- [ ] Put the key in `.env` (keep it out of git):
  ```bash
  CYBERWAVE_API_KEY=your_api_key_here
  # CYBERWAVE_WORKSPACE_ID=...   # only needed if the token covers multiple workspaces
  ```
- [x] Run `01_hello_twin.py` successfully in simulation

---

## SDK cheatsheet (`cyberwave` v0.7.6)

```python
from cyberwave import Cyberwave

from dotenv import load_dotenv; load_dotenv()   # SDK doesn't read .env itself
cw = Cyberwave()                          # reads CYBERWAVE_API_KEY
cw.affect("playground")                   # light sim, no cloud instance; "simulation" = billable MuJoCo run; "live" = real robot

arm = cw.twin("the-robot-studio/so101")   # create a twin from a catalog asset
arm.edit_position(x=1.0, y=0.0, z=0.5)    # place it in the scene
arm.edit_rotation(yaw=90)                 # degrees

names = arm.joints.list()
arm.joints.set({names[0]: 20}, degrees=True)  # default is RADIANS on arm twins: always pass degrees=
print(dict(arm.joints.get(timeout=5)))    # live joint state, radians

dog = cw.twin("unitree/go2")              # locomotion twin
dog.move_forward(0.3)                     # docs: works in playground; SDK 0.7.6 docstring says sim raises NotSimulatedError. Test it.

cw.disconnect()
```

**Core concepts**
- **Twin:** a digital copy of a robot or sensor. The same code drives both the sim and the hardware.
- **Environment:** the scene the twins live in. Use the browser Playground or MuJoCo for physics and RL.
- **`affect("simulation" | "live")`:** switches where your commands go.
- **Extras:** `cyberwave[camera]` (video streaming), `cyberwave[ml]` (vision models), `cyberwave[zenoh]` (edge data bus).
- **Drivers:** subclass `BaseDriver` to expose keyboard controls in the dashboard.
- **Aerial:** `takeoff()`, `land()`, `hover()`.

**Docs:** https://docs.cyberwave.com/overview · **SDK:** https://github.com/cyberwave-os/cyberwave-python

**Useful doc pages**
- Python SDK: https://docs.cyberwave.com/overview/tools/python-sdk.md
- SO-101 in browser: https://docs.cyberwave.com/overview/hello-robot.md · Arm commands: https://docs.cyberwave.com/feature-reference/arm-commands.md · Cartesian: https://docs.cyberwave.com/feature-reference/arm-cartesian-control.md
- Go2 tutorial: https://docs.cyberwave.com/tutorials/go2-digital-to-physical.md · SO-101 teleop/dataset: https://docs.cyberwave.com/tutorials/so101-teleop-dataset.md
- Remote lab (real SO-101): https://docs.cyberwave.com/overview/develop-remote-hardware.md
- Credits: https://docs.cyberwave.com/billing/credits.md · Troubleshooting: https://docs.cyberwave.com/support/troubleshooting.md · Index: https://docs.cyberwave.com/llms.txt

**From the docs:** `disconnect()` does NOT stop a MuJoCo sim (it runs until `duration` expires). Pass `affect("simulation", duration=300)` to cap cost. Camera frames need MuJoCo (not playground).

---

## Planned scripts

| File | Track | Goal | Status |
|---|---|---|---|
| `01_hello_twin.py` | Setup | Create an SO101 twin, move one joint in sim | ✅ runs |
| `cw_utils.py` | Software | Shared connect + twin helper (env-id workaround, warm-up, observer) | ✅ |
| `02_joints_sweep.py` | Software | Sweep all joints, read the state back | ✅ 18/18 via observer |
| `03_go2_walk.py` | Hardware | Go2 locomotion in playground | ✅ walks in browser Playground Mode (stored position unchanged) |
| `04_live.py` | Hardware | Same sweep against a real robot | ⬜ |
| `05_say_a_pose.py` | AI/ML | Text → keyframe pose | ✅ 14 poses, keyword intents + side memory |
| `DEMO.md` | Product | 2-min demo script + 3-line pitch | ✅ |
| `08_thermal_view.py` | Hardware / industry | Heat signatures on the racks (L1 = 47.3 °C hot spot from 06) + FLIR AX8 thermal cam down the aisle; `--off` | ✅ in MuJoCo (hot rack glows yellow); Playground feed ignores heat |
| `07_build_scene.py` | Product / industry | Site plan as code: everything on the 1 m grid (arm (−1, 0), dog (0, 0), racks in columns 1–4 at y = ±1.5); solid colours per type (racks blue, pallets amber, boxes slate); collision off; idempotent; `--remove` | ✅ |
| `06_inspection_walk.py` | Industry (final) | Gemba-walk style inspection: the robot (Go2 or drone) visits waypoints in a datacenter or warehouse and checks noise / visual / temperature at each stop, then writes a report | ⬜ |

## Open-build project ideas (1:30 – 2:30)

1. **Arm follows camera:** use `[camera]` + `[ml]` so the arm tracks a hand or object.
2. **Keyboard or voice teleop:** control the arm or the Go2 with simple commands.
3. **Sim → live demo:** run one script on the sim, then on the real robot, to show `affect()` switching.

Goal: a demo that works in under 2 minutes, and a robot that physically moves (that earns the credits).

---

## Notes

### Intro to Cyberwave


### Physical AI talk


### Hands-on learnings / gotchas
- **SDK 0.7.6 bug:** without `CYBERWAVE_ENVIRONMENT_ID`, `cw.twin("the-robot-studio/so101")` fails with *Asset not found*. Creating the quickstart environment sets `workspace_id`, which hides public catalog assets. Fix: set `CYBERWAVE_ENVIRONMENT_ID` in `.env`.
- **Units:** `arm.joints.set(...)` defaults to **radians** on arm twins (my first run sent ±20 rad). Always pass `degrees=True` or `degrees=False`.
- **SO101 joints** are named `_1`..`_6` (`_1` shoulder pan → `_6` gripper).
- **First command can be dropped** while the controller attaches. Send a warm-up command and wait about 3 s.
- **Readback lies:** `joints.set()` writes the target into the commanding twin's local cache, so reading it back always "passes". Verify through a second client (`cw_utils.observer`). This proves a round trip through the cloud broker, not physics.
- **Playground Mode lives in the browser tab (verified visually, see `docs/screenshots/`):** in the environment page choose SIMULATE → engine **Playground Mode** (free). With that tab open, SDK commands visibly move the twins: the arm sweeps its joints, and the Go2 walks forward and turns. The *server-side* stored position does NOT change (03 measures 0.000 m), because the physics runs in the browser. The EDIT view shows the layout only, not motion.
- **MuJoCo failed to start** for our Quickstart Environment: "failed to initialize simulator: Failed to load environment d7af5b61…" (screenshot 02). Not a credits message. Ask the organizers. The SIMULATE button defaults to MuJoCo, so pick Playground Mode first.
- **Both twins spawn at (0, 0)** and overlap. Moved the arm with `arm.edit_position(x=1.0, y=0, z=0)`.
- **05 say-a-pose:** words → (action, side) intent → one of the 14 catalog keyframe poses → smooth 12-step move. Bug found on the first run: "grab it" after "ready on the left" went to the center. Fixed with a one-variable conversation memory (the last side mentioned). The LLM upgrade only replaces `understand()`.
- **06 inspection walk:** route → walk → sense → judge against real limits (ASHRAE 18–27 °C inlet, 85 dB(A) action level) → findings with severity and actions → `reports/*.md` + `.json`. Sensors are simulated (Playground has no camera); swap only `read_sensors()` for real data. `--dry-run` runs without the API. Sample: `docs/sample_inspection_report.md`.
- **CI smoke is flaky after the merge (13:26 IST):** 14/18 (`_3`–`_5` read 0), then a manual re-run gave 17/18 (`_1` +15 read 0). Different joints each time, always the *previous* value, and the 3 runs before that passed. So the observer misses some MQTT updates; the joints are fine. **Fix (d24eb80):** poll each check for up to 5 s (`CHECK_TIMEOUT`) instead of 3 quick retries. 18/18 locally and on a dev `workflow_dispatch` run. If it ever flakes again: re-create the observer on a stale read, or cross-check via REST `twins.get_raw`.
- **Reported upstream:** the catalog-lookup bug (no env id → quickstart fallback sets `workspace_id` → public assets "not found") was filed as https://github.com/cyberwave-os/cyberwave-python/issues/47, with a minimal repro (reproduced on 0.7.6, 5 Dec). Same root cause as open PR https://github.com/cyberwave-os/cyberwave-python/pull/43 (catalog-wide retry); we commented on both. Once #43 ships, `CYBERWAVE_ENVIRONMENT_ID` is no longer required for catalog lookups.
- **Thermal (08):** heat signature = `metadata.thermal.temperature_c` (found via the editor's Heat signature switch). **Works in MuJoCo only:** the Playground thermal feed ignores it. Pick the camera by `asset.supported_simulation_backends`: `flir/a70` and `a50` are Playground-only (MuJoCo: "No declared simulation camera"), while `flir/ax8` includes MuJoCo and streams about 9 fps. MuJoCo was free today (per the organizers, via the user); stop runs when done.
- **MuJoCo now starts (about 14:00), but scenery must have a fixed base:** with collision off and `fixed_base` False, gravity dropped all 8 racks through the floor: "Simulation diverged … left the scene". 07 now sets `fixed_base=True` on scenery (`cw.twins.update(uuid, fixed_base=True)` keeps other fields; tested). MuJoCo is billed, so stop or reset a run when done.
- **Colour and collision via metadata:** the SDK has no helpers, but the editor's Twin properties dialog writes `metadata.appearance_override.color` and `metadata.physics_override.disable_collision`. `cw.twins.update(uuid, metadata=merged)` sets them and keeps the other fields (tested). There's also a "Heat signature" switch, worth trying for thermal inspection in 06.
- **Scene building (07):** catalog has `cyberwave/server-rack-42u`, `epal` pallets, `generic-box`, `wall`, plus a ModalAI Starling drone. Racks are real scale (about 2 m tall). The catalog wall is about 4 m × 6 m and swamped the scene, so it was dropped. **Edits to existing objects only show after a browser reload** (new objects appear live), and a reload resets SIMULATE to EDIT. From straight above, upright racks looked like they were lying down: check from the side before "fixing" rotations.
- `python-dotenv`: inside heredoc/stdin scripts use `load_dotenv(".env")` (auto-discovery asserts).
- Env: https://cyberwave.com/anjans-workspace/envs/quickstart-environment


### Questions to ask


### People & contacts


---

## Follow-ups

- [ ] Apply to the Cyberwave Builders Program (4 weeks, real robots shipped): https://bit.ly/47JR3Dj
- [ ] Push this repo to GitHub
- [ ] Write up what I built (project overview using `docs/screenshots/`)
- [ ] Ask the organizers: credits, and why MuJoCo fails to load the Quickstart Environment
