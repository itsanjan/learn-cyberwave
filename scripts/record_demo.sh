#!/usr/bin/env bash
# =============================================================================
# record_demo.sh: one-take screen recording of the demo, for LinkedIn
# =============================================================================
#
# Motive
#   A good social clip is one clean take: terminal on the left, robots moving
#   in the browser on the right, no fumbling between commands. This script
#   starts a macOS screen recording, runs the four demo scripts back to back
#   with big captions in between, then stops. You only arrange the windows.
#
# Before running
#   1. Chrome: Quickstart Environment, Playground Mode active, robots AND the blue
#      rack aisle in view (run `python 07_build_scene.py` first if it's missing).
#   2. Terminal on the LEFT half, Chrome on the RIGHT half. Large terminal font.
#   3. Do Not Disturb ON; close email/chat (the recording captures the whole screen).
#   4. First run only: macOS will ask to allow Screen Recording for your terminal
#      app (System Settings → Privacy & Security → Screen Recording).
#
# Run (from the repo root, in a normal terminal window, not inside Claude):
#   bash scripts/record_demo.sh
#
# Output
#   docs/linkedin/media/cyberwave_demo_<time>.mov. LinkedIn accepts .mov directly.
#   That folder is git-ignored on purpose: videos are large (50–200 MB) and git
#   keeps every version forever. Text and small images live in docs/linkedin/.
# =============================================================================
set -euo pipefail
cd "$(dirname "$0")/.."
source .venv/bin/activate

OUT="docs/linkedin/media/cyberwave_demo_$(date +%H%M).mov"
MAX_SECONDS=200   # hard cap, so a stuck script can't record forever (4 scenes ≈ 150 s)

banner() { printf '\n\033[1;36m━━━  %s  ━━━\033[0m\n\n' "$1"; sleep 1.5; }

clear
# -v = video, -V = max length in seconds, -k = show clicks, -x = no shutter sound.
# Runs in the background so the demo can run in the foreground meanwhile.
screencapture -v -k -x -V "$MAX_SECONDS" "$OUT" &
REC=$!
# Always stop the recorder when this script exits, for ANY reason: a failed
# demo step (set -e exits early), Ctrl+C, or normal completion. Without this,
# a failure left screencapture recording an idle screen until the 150 s cap.
stop_recording() {
  kill -INT "$REC" 2>/dev/null || true   # SIGINT = finish writing the file cleanly
  wait "$REC" 2>/dev/null || true
  echo "Saved: $OUT"
}
trap stop_recording EXIT
sleep 2   # let the recorder spin up before anything happens on screen

banner "1/4  Trust: command every joint, verify through an independent client"
python 02_joints_sweep.py 3

banner "2/4  Plain English → intent → one of 14 human-checked poses"
python 05_say_a_pose.py "get ready on the left" "grab it" "now lift it" \
                        "move to the right and let go" "go home"

banner "3/4  Same code, different body: Unitree Go2 walks"
python 03_go2_walk.py

# The closer: the business use case. The Go2 patrols the rack aisle that 07 built,
# and the terminal shows each check and the 2 issues it finds. --seed fixes the
# simulated readings, so every take finds the same faults (no surprises on camera).
banner "4/4  Robot gemba walk: datacenter inspection → report"
python 06_inspection_walk.py --seed 42

banner "github.com/itsanjan/learn-cyberwave · built at the Cyberwave Physical AI workshop, Pune"
sleep 2
# The EXIT trap above stops the recording and prints where it was saved.
