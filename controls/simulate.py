"""Build a simulated conveyor alarm history and a read-only troubleshooting dashboard."""
import csv
import json
from dataclasses import dataclass
from pathlib import Path
import sqlite3

ROOT = Path(__file__).resolve().parent


@dataclass
class Monitor:
    blocked_seconds: int = 0
    missing_feedback_seconds: int = 0
    latched_alarm: str = ""

    def update(self, requested, feedback, blocked, reset):
        self.blocked_seconds = self.blocked_seconds + 1 if requested and blocked else 0
        missing = requested and not feedback
        self.missing_feedback_seconds = self.missing_feedback_seconds + 1 if missing else 0
        if reset and not requested and not feedback and not blocked:
            self.latched_alarm = ""
        if not self.latched_alarm:
            if self.missing_feedback_seconds >= 3:
                self.latched_alarm = "Motor feedback missing"
            elif self.blocked_seconds >= 5:
                self.latched_alarm = "Photoeye blocked"
        if self.latched_alarm:
            return "Fault", self.latched_alarm
        if requested:
            return ("Running" if feedback else "Starting"), ""
        return "Stopped", ""


def scenario_inputs(scenario, tick):
    if scenario == "Normal":
        return 2 <= tick < 24, 3 <= tick < 24, False, False
    if scenario == "Blocked photoeye":
        return 2 <= tick < 14, 3 <= tick < 14, 8 <= tick < 17, tick in (15, 18)
    return 2 <= tick < 8, False, False, tick == 10


def write_csv(name, headings, records):
    with (ROOT / name).open("w", newline="", encoding="utf-8") as stream:
        writer = csv.writer(stream, lineterminator="\n")
        writer.writerow(headings)
        writer.writerows(records)


def main():
    rows = []
    for scenario in ("Normal", "Blocked photoeye", "Missing motor feedback"):
        monitor = Monitor()
        for tick in range(30):
            requested, feedback, blocked, reset = scenario_inputs(scenario, tick)
            status, alarm = monitor.update(requested, feedback, blocked, reset)
            rows.append((scenario, tick, int(requested), int(feedback),
                         int(blocked), int(reset), status, alarm))

    with sqlite3.connect(":memory:") as db:
        db.execute("""CREATE TABLE telemetry (
            scenario TEXT, tick INTEGER, requested INTEGER, feedback INTEGER,
            blocked INTEGER, reset INTEGER, status TEXT, alarm TEXT,
            PRIMARY KEY (scenario, tick)
        )""")
        db.executemany("INSERT INTO telemetry VALUES (?, ?, ?, ?, ?, ?, ?, ?)", rows)
        db.executescript((ROOT / "analysis.sql").read_text())
        incidents = db.execute("SELECT * FROM alarm_events ORDER BY scenario, first_second").fetchall()

    expected = [
        ("Blocked photoeye", "Photoeye blocked", 12, 17, 6),
        ("Missing motor feedback", "Motor feedback missing", 4, 9, 6),
    ]
    if len(rows) != 90 or incidents != expected:
        raise ValueError("Scenario results did not match the expected alarm events")
    if sum(row[-1] for row in incidents) != sum(bool(row[-1]) for row in rows):
        raise ValueError("Incident lengths do not reconcile to alarm samples")

    write_csv("telemetry.csv", ["scenario", "second", "run_request", "running_feedback",
                              "photoeye_blocked", "reset_request", "status", "alarm"], rows)
    write_csv("alarm-events.csv", ["scenario", "alarm", "first_second", "last_second", "samples"], incidents)
    with (ROOT / "telemetry.csv").open(encoding="utf-8") as stream:
        payload = json.dumps(list(csv.DictReader(stream)), separators=(",", ":"))
    template = (ROOT / "dashboard.template.html").read_text(encoding="utf-8")
    (ROOT / "dashboard.html").write_text(template.replace("{{TELEMETRY}}", payload), encoding="utf-8")
    print("Verified 90 samples, two alarm events, no false alarms in normal operation, and reset behavior.")


if __name__ == "__main__":
    main()
