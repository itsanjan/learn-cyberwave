# Build with Cyberwave: The Physical AI Workshop

**Date:** 2026-12-05 · 10:00 AM – 3:00 PM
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
dog.move_forward(0.3)                     # live/driver only: raises NotSimulatedError in sim

cw.disconnect()
```

**Core concepts**
- **Twin:** a digital copy of a robot or sensor. The same code drives both the sim and the hardware.
- **Environment:** the scene the twins live in. Use the browser Playground or MuJoCo for physics and RL.
- **`affect("simulation" | "live")`:** switches where your commands go.
- **Extras:** `cyberwave[camera]` (video streaming), `cyberwave[ml]` (vision models), `cyberwave[zenoh]` (edge data bus).
- **Drivers:** subclass `BaseDriver` to expose keyboard controls in the dashboard.
- **Aerial:** `takeoff()`, `land()`, `hover()`.

**Docs:** https://docs.cyberwave.com · **SDK:** https://github.com/cyberwave-os/cyberwave-python

---

## Planned scripts

| File | Goal | Status |
|---|---|---|
| `01_hello_twin.py` | Create an SO101 twin, move one joint in sim | ✅ runs |
| `02_joints_sweep.py` | Loop through all joints, read state back | ⬜ |
| `03_go2_walk.py` | Drive the Go2 dog in sim | ⬜ |
| `04_live.py` | Same code against a real robot at the venue | ⬜ |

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
- `python-dotenv`: inside heredoc/stdin scripts use `load_dotenv(".env")` (auto-discovery asserts).
- Env: https://cyberwave.com/anjans-workspace/envs/quickstart-environment


### Questions to ask


### People & contacts


---

## Follow-ups

- [ ] Apply to the Cyberwave Builders Program (4 weeks, real robots shipped): https://bit.ly/47JR3Dj
- [ ] Push this repo to GitHub
- [ ] Write up what I built
