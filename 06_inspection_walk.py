"""
06: Inspection walk. A robot "gemba walk" through a datacenter or warehouse.
============================================================================

Motive
------
A *gemba walk* (Lean / Toyota Production System) means "go to where the work
happens, look, and record what you see", instead of managing from a dashboard.
Facilities teams do this every day: walk the datacenter aisles, listen for a
failing fan, feel for a hot spot, spot an open rack door. Robots like the
Unitree Go2 (and inspection drones) are now sold to do exactly this, on a
schedule, at 3 a.m., the same way every time.

This script is that workflow end to end, with every piece a real deployment has:
    route (waypoints) → walk → sense at each stop → compare to thresholds
    → findings with severity + follow-up action → inspection report
(Track: industry. It ties together the robot control from 01–05 with a real
business process.)

What's real and what's simulated
--------------------------------
- REAL: the Go2 twin walks the route (visible in the browser's Playground Mode),
  the thresholds (e.g. ASHRAE inlet temperature 18–27 °C), the decision logic,
  and the report.
- SIMULATED: the sensor readings. Playground has no cameras or microphones, so
  `read_sensors()` makes realistic numbers (seeded, so runs are repeatable) and
  injects one anomaly to find. In a real deployment you'd swap ONLY that
  function for real data: the Go2's camera through cw.models, a thermal camera,
  a microphone. Same pattern as 05: keep the "brain" swappable.

How it works
------------
1. Pick a site profile (datacenter | warehouse): its stops, what to check at
   each, and the limits.
2. For each stop: turn and walk there, pause (the robot "dwells" to measure),
   read the sensors, judge each reading against its limit.
3. Write reports/inspection_<site>_<time>.md (for humans) and .json (for
   machines: a ticketing system, a dashboard).

Run:
  python 06_inspection_walk.py                         # datacenter, robot walks
  python 06_inspection_walk.py --site warehouse
  python 06_inspection_walk.py --dry-run               # no robot/API: logic + report only
  python 06_inspection_walk.py --anomaly none          # a clean walk (no injected fault)
"""
import argparse
import json
import math
import random
import time
from dataclasses import asdict, dataclass, field
from datetime import datetime
from pathlib import Path

# ---------------------------------------------------------------- site profiles
# Each stop: a name, how to get there from the previous stop (turn, then walk),
# and which checks to run. Limits are per check, from the site profile.
# Turns are in degrees here (easy to read) and converted to radians for the SDK.
SITES = {
    "datacenter": {
        "stops": [
            {"id": "A", "name": "Cold aisle, row 1", "turn": 0,   "walk": 0.5, "checks": ["temp", "noise"]},
            {"id": "B", "name": "Hot aisle, row 1",  "turn": 90,  "walk": 0.4, "checks": ["temp", "noise"]},
            {"id": "C", "name": "Rack row 2 (front)", "turn": 90, "walk": 0.5, "checks": ["visual", "temp"]},
            {"id": "D", "name": "UPS / battery room", "turn": 90, "walk": 0.4, "checks": ["temp", "noise", "visual"]},
        ],
        # Why these numbers:
        #  temp: ASHRAE recommended server *inlet* range is 18–27 °C. Hot aisles
        #        run hotter by design, so stop B gets its own, higher limit.
        #  noise: busy server rooms sit around 70–80 dB(A). A sudden rise often
        #         means a fan bearing failing.
        "limits": {
            "temp":  {"default": (18.0, 27.0), "B": (25.0, 45.0), "D": (15.0, 30.0)},
            "noise": {"default": (0.0, 80.0)},
        },
        "visual_ok": ["all clear"],
        "visual_faults": ["rack door open", "amber fault LED", "cable on floor"],
        "baseline": {"temp": {"default": 22.0, "B": 36.0, "D": 24.0}, "noise": 72.0},
        "anomaly_stop": "B",   # default injected fault: a hot spot in the hot aisle
    },
    "warehouse": {
        "stops": [
            {"id": "A", "name": "Dock door 3",       "turn": 0,   "walk": 0.5, "checks": ["visual"]},
            {"id": "B", "name": "Racking aisle 12",  "turn": 90,  "walk": 0.5, "checks": ["visual", "noise"]},
            {"id": "C", "name": "Forklift charging", "turn": 90,  "walk": 0.4, "checks": ["temp", "visual"]},
            {"id": "D", "name": "Conveyor line 2",   "turn": 90,  "walk": 0.4, "checks": ["noise", "temp"]},
        ],
        # Why these numbers:
        #  temp: lead-acid/Li-ion charging areas should stay under about 35 °C.
        #  noise: 85 dB(A) is the common workplace action level for hearing protection.
        "limits": {
            "temp":  {"default": (5.0, 35.0)},
            "noise": {"default": (0.0, 85.0)},
        },
        "visual_ok": ["all clear"],
        "visual_faults": ["blocked fire exit", "damaged racking", "spill on floor"],
        "baseline": {"temp": {"default": 24.0}, "noise": 74.0},
        "anomaly_stop": "D",   # default injected fault: a noisy conveyor bearing
    },
}

DWELL = 2.0   # seconds the robot pauses at each stop "to measure" (real sensors need settle time)
WALK_WAIT = 3.0  # seconds to let each walk/turn command play out in the browser


# ---------------------------------------------------------------- data shapes
@dataclass
class Finding:
    """One check at one stop. The unit a facilities team acts on."""
    stop: str
    check: str
    value: object
    limit: str
    ok: bool
    severity: str = "ok"          # ok | warning | critical
    action: str = ""              # what a human should do next


@dataclass
class Report:
    site: str
    started: str
    robot: str
    findings: list = field(default_factory=list)


# ---------------------------------------------------------------- sensing (SIMULATED)
def read_sensors(site: dict, stop: dict, rng: random.Random, anomaly: bool) -> dict:
    """Return {check: reading} for this stop. THIS is the function to replace
    with real sensors (camera + cw.models for visual, thermal, microphone).

    Readings = site baseline + small random noise. If `anomaly`, one reading is
    pushed out of range so the walk has something real to find.
    """
    base = site["baseline"]
    out = {}
    for check in stop["checks"]:
        if check == "temp":
            t = base["temp"].get(stop["id"], base["temp"]["default"])
            out["temp"] = round(t + rng.uniform(-1.5, 1.5) + (12.0 if anomaly else 0.0), 1)
        elif check == "noise":
            out["noise"] = round(base["noise"] + rng.uniform(-3, 3) + (14.0 if anomaly else 0.0), 1)
        elif check == "visual":
            # A real detector returns (label, confidence); we mimic that shape.
            label = rng.choice(site["visual_faults"]) if anomaly else site["visual_ok"][0]
            out["visual"] = {"label": label, "confidence": round(rng.uniform(0.82, 0.97), 2)}
    return out


# ---------------------------------------------------------------- judging
def judge(site: dict, stop: dict, check: str, value) -> Finding:
    """Compare one reading to its limit and decide severity + follow-up."""
    sid = stop["id"]
    if check == "visual":
        ok = value["label"] in site["visual_ok"]
        return Finding(
            stop=sid, check=check, value=value, limit=f"one of {site['visual_ok']}", ok=ok,
            severity="ok" if ok else "warning",
            action="" if ok else f"Photograph and log '{value['label']}'; notify the area owner.",
        )

    lo, hi = site["limits"][check].get(sid, site["limits"][check]["default"])
    ok = lo <= value <= hi
    # How far out of range decides how urgent: within 10% of the band = warning.
    margin = 0.10 * (hi - lo)
    severity = "ok" if ok else ("warning" if (lo - margin) <= value <= (hi + margin) else "critical")
    actions = {
        "temp": "Check airflow and blanking panels; open a facilities ticket.",
        "noise": "Listen for a failing fan or bearing; schedule maintenance.",
    }
    return Finding(
        stop=sid, check=check, value=value, limit=f"{lo}–{hi}", ok=ok, severity=severity,
        action="" if ok else actions[check],
    )


# ---------------------------------------------------------------- walking
def walk_to(dog, stop: dict) -> None:
    """Turn, then walk forward, to reach the next stop. Relative moves only:
    Playground doesn't report position back (see 03), so there's no closed-loop
    navigation here. A real deployment would use a map plus localisation."""
    if stop["turn"]:
        dog.turn_left(math.radians(stop["turn"]))   # SDK turns take radians
        time.sleep(WALK_WAIT)
    dog.move_forward(stop["walk"])                   # metres
    time.sleep(WALK_WAIT)


# ---------------------------------------------------------------- report
def write_report(report: Report, stops: list) -> Path:
    """Markdown for humans + JSON for machines, in reports/ (git-ignored)."""
    out = Path(__file__).with_name("reports")
    out.mkdir(exist_ok=True)
    stem = f"inspection_{report.site}_{report.started.replace(':', '').replace('-', '')}"
    (out / f"{stem}.json").write_text(json.dumps(asdict(report), indent=2))

    names = {s["id"]: s["name"] for s in stops}
    problems = [f for f in report.findings if not f.ok]
    icon = {"ok": "✅", "warning": "⚠️", "critical": "🛑"}
    lines = [
        f"# Inspection report: {report.site}",
        "",
        f"- **Started:** {report.started}",
        f"- **Robot:** {report.robot}",
        f"- **Stops:** {len(stops)} · **Checks:** {len(report.findings)} · **Issues:** {len(problems)}",
        "",
        "## Findings",
        "",
        "| Stop | Check | Reading | Limit | Result |",
        "|---|---|---|---|---|",
    ]
    for f in report.findings:
        val = f"{f.value['label']} ({f.value['confidence']:.0%})" if f.check == "visual" else f.value
        lines.append(f"| {f.stop}: {names[f.stop]} | {f.check} | {val} | {f.limit} | {icon[f.severity]} {f.severity} |")
    lines += ["", "## Follow-up actions", ""]
    lines += [f"- [ ] **{f.stop} {f.check}** ({f.severity}): {f.action}" for f in problems] or ["- None. All checks passed."]
    lines += ["", "_Sensor readings are simulated in this demo; the route, thresholds and logic are real._"]
    path = out / f"{stem}.md"
    path.write_text("\n".join(lines) + "\n")
    return path


# ---------------------------------------------------------------- main
def main() -> None:
    p = argparse.ArgumentParser(description=__doc__.split("\n")[1])
    p.add_argument("--site", choices=SITES, default="datacenter")
    p.add_argument("--anomaly", default=None, help="stop id to inject a fault at, or 'none' (default: the site's usual one)")
    p.add_argument("--seed", type=int, default=42, help="random seed, so runs are repeatable")
    p.add_argument("--dry-run", action="store_true", help="skip the robot: run the logic and write the report only")
    args = p.parse_args()

    site = SITES[args.site]
    anomaly_stop = site["anomaly_stop"] if args.anomaly is None else args.anomaly.upper()
    rng = random.Random(args.seed)

    cw = dog = None
    if not args.dry_run:
        # Imported here so --dry-run works without credentials.
        from cw_utils import GO2, connect, get_twin
        cw = connect("playground")
        dog = get_twin(cw, GO2, warmup=False)   # warm-up is a joint command, meant for arms

    report = Report(
        site=args.site,
        started=datetime.now().isoformat(timespec="seconds"),
        robot=str(getattr(dog, "uuid", "dry-run (no robot)")),
    )
    print(f"Gemba walk: {args.site}, {len(site['stops'])} stops, fault injected at: {anomaly_stop}\n")

    try:
        for stop in site["stops"]:
            print(f"→ {stop['id']}: {stop['name']}")
            if dog is not None:
                walk_to(dog, stop)
            time.sleep(DWELL if dog is not None else 0)
            readings = read_sensors(site, stop, rng, anomaly=(stop["id"] == anomaly_stop))
            for check, value in readings.items():
                f = judge(site, stop, check, value)
                report.findings.append(f)
                mark = "✓" if f.ok else ("!" if f.severity == "warning" else "✗")
                print(f"   {mark} {check:<6} {value}  (limit {f.limit})")
    finally:
        if cw is not None:
            cw.disconnect()

    path = write_report(report, site["stops"])
    issues = sum(not f.ok for f in report.findings)
    print(f"\n{issues} issue(s) found. Report: {path.relative_to(Path(__file__).parent)}")


if __name__ == "__main__":
    main()
