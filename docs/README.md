# Screenshots

Visual proof of each example running in the Cyberwave web app (Quickstart Environment). Captured during the workshop build. Used later for the project overview.

| File | Script | What it shows |
|---|---|---|
| `screenshots/00_scene_overlapping_twins.jpg` | `01_hello_twin.py` | Both twins spawned at (0, 0), so they overlap in the scene |
| `screenshots/01_so101_arm_edit_mode.jpg` | `01_hello_twin.py` | SO-101 arm moved to x = 1 in edit mode |
| `screenshots/02_mujoco_failed_to_load_env.jpg` | `01_hello_twin.py` (`CW_MODE=simulation`) | MuJoCo error panel: the Quickstart Environment failed to load |
| `screenshots/03_sweep_playground_before.jpg` | `02_joints_sweep.py` | Sweep starting, arm at rest |
| `screenshots/04_sweep_playground_shoulder_pan_moved.jpg` | `02_joints_sweep.py` | Shoulder pan joint moved during the sweep |
| `screenshots/05_sweep_playground_later_joint.jpg` | `02_joints_sweep.py` | A later joint moved during the sweep |
| `screenshots/06_go2_before_walk.jpg` | `03_go2_walk.py` | Go2 dog before any command |
| `screenshots/07_go2_after_move_forward.jpg` | `03_go2_walk.py` | Go2 after `move_forward(0.5)` |
| `screenshots/08_go2_after_turn_left.jpg` | `03_go2_walk.py` | Go2 after `turn_left(pi/4)` |
| `screenshots/09_say_pose_seq1.jpg` | `05_say_a_pose.py` | Pick-and-place sequence, step 1 |
| `screenshots/10_say_pose_seq2.jpg` | `05_say_a_pose.py` | Pick-and-place sequence, step 2 |
| `screenshots/11_say_pose_seq3.jpg` | `05_say_a_pose.py` | Pick-and-place sequence, step 3 |
| `screenshots/12_say_pose_seq4_home.jpg` | `05_say_a_pose.py` | Pick-and-place sequence, back at home pose |
| `screenshots/13_inspection_walk_stop_a.jpg` | `06_inspection_walk.py` | Go2 at the first inspection stop |
| `screenshots/14_inspection_walk_turning.jpg` | `06_inspection_walk.py` | Go2 turning between stops |
| `screenshots/15_inspection_walk_later_stop.jpg` | `06_inspection_walk.py` | Go2 at a later stop |
| `screenshots/17_datacenter_scene.jpg` | `07_build_scene.py` | Datacenter aisle with server racks, the dog and the arm |
| `screenshots/16_scene_lined_up.jpg` | `02_joints_sweep.py` / demo | Both twins lined up on one line for the demo: arm at x = -0.6, dog at x = +0.6 |
| `OVERVIEW.md` | (project overview) | One document covering every example, with all screenshots 00–15 and a diagram of the pipeline |
| `gifs/so101_say_a_pose.gif` | `05_say_a_pose.py` | Arm doing pick-and-place from plain English (animated) |
| `gifs/go2_walk.gif` | `03_go2_walk.py` | Go2 walking forward and turning in browser Playground Mode (animated) |
| `linkedin/` | (LinkedIn kit) | Draft post, posting checklist, and the one-take demo recording script's output folder (videos are git-ignored) |
| `screenshots/18_thermal_mujoco_scene.jpg` | `08_thermal_view.py` | Thermal view: racks with heat signatures in the MuJoCo scene |
| `screenshots/19_thermal_feed_hot_rack.png` | `08_thermal_view.py` | Thermal camera feed with the hot rack (L1, 47.3 °C) glowing |

Note: the screenshots show the environment UUID and run IDs, but no API keys.
