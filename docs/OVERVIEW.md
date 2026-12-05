# learn-cyberwave: project overview

> One day, six small robot programs, one codebase that drives both the simulator and (soon) real hardware.
> Built at the **Build with Cyberwave: Physical AI Workshop**, Technogise, Pune, 5 Dec 2026.

**Motive.** This page is the story of the repo: what was built, why, what each example proves (with screenshots), what broke along the way, and what comes next. Read it top to bottom in about 5 minutes. The code itself lives in the numbered scripts at the repo root.

---

## 1. What is Cyberwave, in one paragraph

Cyberwave gives every robot a **digital twin**: a copy in the cloud that you program with the same Python SDK whether it's simulated or real. `cw.affect("playground" | "simulation" | "live")` decides where commands go: a free in-browser sim, a billed MuJoCo physics run, or the physical robot. Commands travel over MQTT, the same message bus the real robots use, so code tested on the twin is the code that runs on hardware.

```mermaid
flowchart LR
    S["Python scripts<br/>01–06 + cw_utils"] -->|SDK · REST + MQTT| C["Cyberwave cloud<br/>twins · environment"]
    C --> P["Playground<br/>(browser tab, free)"]
    C -. billed .-> M["MuJoCo sim"]
    C -. affect('live') .-> R["Real robot<br/>SO-101 / Go2"]
    O["Observer client<br/>(independent check)"] -->|MQTT| C
    G["GitHub Actions<br/>lint + playground smoke test"] --> S
```

## 2. The plan: one small example per skill track

| Track | Example | What it proves |
|---|---|---|
| Setup | `01_hello_twin.py` | The whole chain works: key → environment → twin → motion |
| Software | `02_joints_sweep.py` + `cw_utils.py` | Command, then *verify* through an independent client; reusable helpers; CI smoke test |
| Hardware | `03_go2_walk.py` | Locomotion vs joints; sim and real don't report the same things |
| AI/ML | `05_say_a_pose.py` | Plain English → intent → a *grounded* action |
| Product | `DEMO.md` | A 2-minute showcase that can't surprise you on stage |
| Industry | `06_inspection_walk.py` | A real business workflow: a robot gemba walk with a report |
| Hardware (pending) | `04_live.py` | Same sweep on a real SO-101 (needs a venue robot) |

---

## 3. The examples

### 3.1 The scene: two twins, one environment

Both twins were created at the origin, so the arm spawned *inside* the dog. One `edit_position(x=1.0)` call fixed the layout.

| Before: twins overlapping | After: arm moved 1 m |
|---|---|
| ![overlap](screenshots/00_scene_overlapping_twins.jpg) | ![separated](screenshots/01_so101_arm_edit_mode.jpg) |

Stage 07 then furnishes the empty grid as a datacenter aisle: two rows of server racks, placed by `07_build_scene.py`. The arm and the dog share the same scene.

![datacenter scene](screenshots/17_datacenter_scene.jpg)

### 3.2 `02` Joint sweep: command, then verify

Each of the SO-101's 6 joints goes to +15°, −15° and 0°, and after every move the position is read back **through a second, independent client**. Why: the SDK writes your *target* into the commanding twin's local cache, so reading it back there always "passes". My first version reported a fake 18/18 for exactly that reason.

| Before | Shoulder pan moved |
|---|---|
| ![before](screenshots/03_sweep_playground_before.jpg) | ![moved](screenshots/04_sweep_playground_shoulder_pan_moved.jpg) |

**Result:** 18/18 within ±2°. The script exits non-zero on any failure, so it doubles as the **CI smoke test** that runs on every merge to `main` (playground only; a guard refuses billed or live runtimes in CI).

### 3.3 `03` Go2 walk: settling a docs-vs-SDK disagreement

The docs said locomotion works in the playground, while an SDK docstring said it raises `NotSimulatedError`. An experiment settled it: the dog **does walk** in the browser's Playground Mode, but the server-side stored position stays at (0, 0), because the playground physics runs *in the browser tab*.

| Standing | Walked forward | Turned left |
|---|---|---|
| ![](screenshots/06_go2_before_walk.jpg) | ![](screenshots/07_go2_after_move_forward.jpg) | ![](screenshots/08_go2_after_turn_left.jpg) |

### 3.4 `05` Say a pose: natural language → grounded action

`"get ready on the left"` → `understand()` → `(ready, left)` → one of the **14 keyframe poses** that ship with the SO-101 → a smooth 12-step move.
The AI only *chooses* among poses a human already checked; it never invents joint angles. It's the same principle as giving an LLM tools instead of raw control. A one-variable conversation memory fixed a real bug ("grab it" after "left" went to the center).

| Ready, left | Grab | Lift | Home |
|---|---|---|---|
| ![](screenshots/09_say_pose_seq1.jpg) | ![](screenshots/10_say_pose_seq2.jpg) | ![](screenshots/11_say_pose_seq3.jpg) | ![](screenshots/12_say_pose_seq4_home.jpg) |

Upgrade path: replace only `understand()` with an LLM call. The pose library and the motion code stay the same.

### 3.5 `06` Inspection walk: a robot gemba walk

The industry finale. The Go2 walks a 4-stop route through a **datacenter** (cold aisle → hot aisle → rack row → UPS room) or a **warehouse** profile, takes noise, temperature and visual readings at each stop, judges them against real limits (ASHRAE 18–27 °C server inlet, 85 dB(A) noise action level), and writes a report with severity and follow-up actions.

| At stop A | Turning to the next stop | Later stop |
|---|---|---|
| ![](screenshots/13_inspection_walk_stop_a.jpg) | ![](screenshots/14_inspection_walk_turning.jpg) | ![](screenshots/15_inspection_walk_later_stop.jpg) |

It found the injected fault: **hot aisle 47.3 °C (critical)** and a **fan-noise warning**. See the [sample inspection report](sample_inspection_report.md).
*Honest scope:* the sensor readings are simulated (the playground has no camera or microphone). The route, thresholds, decisions and report are real. A real deployment replaces only `read_sensors()`.


### 3.6 `08` Thermal view: seeing the hot rack

Stage 08 gives the racks a heat signature (metadata `thermal.temperature_c`): seven racks at 35 °C, and rack L1 at 47.3 °C, the same hot spot the inspection walk found. A FLIR AX8 thermal camera watches the aisle, and the hot rack shows up yellow in the feed.

![thermal feed, hot rack](screenshots/19_thermal_feed_hot_rack.png)

*Honest scope:* this works in MuJoCo only. The thermal camera has to be picked by `supported_simulation_backends`; the a70 and a50 models are Playground-only.

---

## 4. What broke, and what it taught

| Problem | Cause | Fix / lesson |
|---|---|---|
| `Asset 'the-robot-studio/so101' not found` | SDK 0.7.6: auto-creating the Quickstart Environment sets `workspace_id`, which hides the public catalog | Set `CYBERWAVE_ENVIRONMENT_ID` in `.env`. **Read the library source when the docs disagree with reality.** | Upstream bug: [cyberwave-python#47](https://github.com/cyberwave-os/cyberwave-python/issues/47), fix in progress: [#43](https://github.com/cyberwave-os/cyberwave-python/pull/43).
| An arm command sent ±20 **radians** | Arm `joints.set()` defaults to radians | Always pass `degrees=` explicitly. **Units are a safety issue on real hardware.** |
| A fake 18/18 joint check | The commanding twin's cache echoes its own targets | Verify through an independent observer. **Never trust a readback from the thing you commanded.** |
| The first command sometimes ignored | The controller policy attaches on first use | Warm-up command plus a 3 s wait in `get_twin()` |
| MuJoCo: "Failed to load environment" | Server-side; under investigation with the organizers | Use **Playground Mode** (free); SIMULATE defaults to MuJoCo, so switch the engine first |
| The Go2 "didn't move" (server position unchanged) | Playground physics runs in the browser | Verify visually; closed-loop navigation needs MuJoCo or a real robot |
| A CI workflow called the live API on every push | It started as a quick hello-world workflow | Replaced by `smoke.yml`: main + manual only, playground only, with a guard in `cw_utils` |

## 5. How it was built

- **Two Claude Code sessions, pair-programming style.** A *builder* wrote and ran the scripts; a *maintainer* updated the README, CI, docstrings and PRs after every stage. File ownership was split to avoid edit clashes, and the rules live in [`CLAUDE.md`](../CLAUDE.md).
- **One stage, one PR**, reviewed and merged by a human. `.env` checked out of every diff.
- **Every module opens with a title and a motive**, and comments explain *why* (units, safety, workarounds), because this is a learning repo.
- **Visual verification** via Chrome automation: each claim in this doc has a screenshot.

## 6. Skills shown

- **Software:** SDK integration over REST and MQTT, reusable helpers, debugging a library bug from its source, verification design, CI with safe secrets handling.
- **Hardware:** joint limits and units, servo specs (Feetech STS3215), arm vs legged locomotion, sim-to-real gaps, safety-first defaults.
- **AI/ML:** a natural-language → intent → grounded-action pipeline, conversation context, a clean swap point for an LLM.
- **Product:** scoping to 2-minute demos, run sheets with fallbacks, documentation with evidence.
- **Industry:** translating a Lean practice (gemba walk) into a robot workflow with real thresholds and actionable output.

## 7. What's next

1. **`04_live.py`:** run `02` against a real SO-101 (`affect("live")`, ≤15°, one joint at a time).
2. **Real sensing for `06`:** Go2 camera + `cw.models` for the visual check; a thermal camera and a microphone; then a drone variant (`takeoff()` / `hover()` / `land()`) for high racking.
3. **LLM `understand()`** for `05`, with the pose library exposed as tools.
4. **Fix MuJoCo** (with the organizers) to get physics-based navigation and camera frames.
5. **Cyberwave Builders Program:** apply, 4 weeks with real robots.

---

*Start here:* [README](../README.md) · run sheet: [DEMO.md](../DEMO.md) · day notes: [SESSION.md](../SESSION.md) · all screenshots: [docs/README.md](README.md)
