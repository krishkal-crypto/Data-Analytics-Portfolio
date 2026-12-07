# Conveyor Controls and Alarm Analysis

A portfolio simulation that combines equipment monitoring, PLC-style state logic, and SQL troubleshooting. It models a conveyor's run request, motor-running feedback, and a photoeye that detects when its beam stays blocked. All signals are synthetic. The Python model observes a simulated conveyor. It sends no commands to equipment.

## How to walk through it

| Scenario | Signals to compare | Expected result |
|---|---|---|
| Normal operation | Run request, then motor-running feedback | The conveyor state moves from stopped to starting to running. No alarm triggers. |
| Blocked photoeye | Motor feedback is present and the beam stays blocked | The alarm begins at second 12. A reset request at second 15 leaves the alarm active while the beam is blocked. The alarm clears at second 18. |
| Missing motor feedback | Run request is present and running feedback stays off | The alarm begins at second 4. The simulated request returns to off and the alarm clears on reset at second 10. |

## What the project demonstrates

1. **Controls.** The monitor distinguishes a run request from confirmation that the motor is running. It uses consecutive samples to distinguish brief delays from persistent symptoms. The alarm remains visible after the trigger goes away until the simulated reset conditions are met.
2. **SCADA concepts.** The [read-only equipment view](dashboard.html) shows tag values, state changes, and alarm history. Select a scenario and compare the signals before, during, and after the alarm.
3. **Analytics.** [SQLite window functions](analysis.sql) group repeated alarm samples into incident records. The [alarm history](alarm-events.csv) shows when each incident first and last appeared.

The timers and reset rules are examples for this simulation. The project does not model machine safety or establish site procedures.

## Run and verify

Run `python controls/simulate.py` from the repository root. It uses Python's standard library. The script checks all 90 samples, both incident boundaries, and whether incident counts reconcile to the sample data. It writes [telemetry.csv](telemetry.csv), [alarm-events.csv](alarm-events.csv), and the dashboard.

Download `dashboard.html` from GitHub and open it in your browser. The dashboard includes a snapshot of the validated simulation.

## A short interview answer

> This project simulates the troubleshooting side of a conveyor control system. I can compare a run request with motor-running feedback and check whether a photoeye stays blocked. The simulated alarms have a short delay and stay visible until a reset. SQL turns the individual alarm readings into an incident history, so I can explain when the fault began and what the system was reporting at the time.
