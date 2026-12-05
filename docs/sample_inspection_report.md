# Inspection report: datacenter

- **Started:** 2026-12-05T12:53:28
- **Robot:** 09f0094d-9a88-4dbd-8d87-08ef5822fda7
- **Stops:** 4 · **Checks:** 9 · **Issues:** 2

## Findings

| Stop | Check | Reading | Limit | Result |
|---|---|---|---|---|
| A: Cold aisle, row 1 | temp | 22.4 | 18.0–27.0 | ✅ ok |
| A: Cold aisle, row 1 | noise | 69.2 | 0.0–80.0 | ✅ ok |
| B: Hot aisle, row 1 | temp | 47.3 | 25.0–45.0 | 🛑 critical |
| B: Hot aisle, row 1 | noise | 84.3 | 0.0–80.0 | ⚠️ warning |
| C: Rack row 2 (front) | visual | all clear (93%) | one of ['all clear'] | ✅ ok |
| C: Rack row 2 (front) | temp | 22.5 | 18.0–27.0 | ✅ ok |
| D: UPS / battery room | temp | 25.2 | 15.0–30.0 | ✅ ok |
| D: UPS / battery room | noise | 69.5 | 0.0–80.0 | ✅ ok |
| D: UPS / battery room | visual | all clear (88%) | one of ['all clear'] | ✅ ok |

## Follow-up actions

- [ ] **B temp** (critical): Check airflow and blanking panels; open a facilities ticket.
- [ ] **B noise** (warning): Listen for a failing fan or bearing; schedule maintenance.

_Sensor readings are simulated in this demo; the route, thresholds and logic are real._
