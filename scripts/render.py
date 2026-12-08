#!/usr/bin/env python3
"""Render runtime files from the active Terraform output or planned output."""
import argparse
import json
import re
import tempfile
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
SOURCE = {"type": "prometheus", "uid": "hospital-prometheus"}
METRIC = re.compile(r"\b(up|node_[a-zA-Z0-9_]+)(\{[^}]*\})?")


def atomic_write(path, data):
    path.parent.mkdir(parents=True, exist_ok=True)
    with tempfile.NamedTemporaryFile(mode="w", dir=path.parent, delete=False) as file:
        temporary = Path(file.name)
        file.write(data)
    temporary.chmod(0o644)
    temporary.replace(path)


def write_json(path, data):
    atomic_write(path, json.dumps(data, indent=2) + "\n")


def scoped(expression, hospital_id):
    labels = f'job="hospitals",hospital_id="{hospital_id}"'

    def add_labels(match):
        extra = "," + match[2][1:-1] if match[2] else ""
        return match[1] + "{" + labels + extra + "}"

    return METRIC.sub(add_labels, expression)


class Dashboard:
    def __init__(self, uid, title):
        self.uid, self.title = uid, title
        self.panels = []
        self.y = 0

    def row(self, title):
        self.add({"type": "row", "title": title}, 0, 24, 1)
        self.y += 1

    def add(self, panel, x, width, height):
        self.panels.append(dict(panel, id=len(self.panels) + 1,
                                gridPos={"x": x, "y": self.y, "w": width, "h": height}))

    def metrics(self, metrics, hospital_id=None):
        for start in range(0, len(metrics), 2):
            for position, (title, expression, unit) in enumerate(metrics[start:start + 2]):
                self.add({"type": "timeseries", "title": title, "datasource": SOURCE,
                          "targets": [{"refId": "A", "expr": scoped(expression, hospital_id)}],
                          "fieldConfig": {"defaults": {"unit": unit}}}, position * 12, 12, 8)
            self.y += 8

    def stats(self, specs, hospital_id=None, link=None):
        for position, (title, expression, unit, kind) in enumerate(specs):
            query = scoped(expression, hospital_id) if hospital_id else expression
            target = {"refId": "A", "expr": query, "instant": True, "range": False}
            width = 24 // len(specs)
            colors = {"status": [("red", None), ("green", 1)],
                      "used": [("green", None), ("orange", 70), ("red", 90)],
                      "free": [("red", None), ("orange", 536870912), ("green", 1073741824)]}
            steps = colors.get(kind, [("blue", None)])
            mappings = [{"type": "special", "options": {"match": "null", "result": {
                "text": "Missing", "color": "gray"}}}]
            if kind == "status":
                mappings.append({"type": "value", "options": {
                    "0": {"text": "Failed", "color": "red"}, "1": {"text": "Healthy", "color": "green"}}})
            config = {"unit": unit, "noValue": "Missing", "mappings": mappings,
                      "thresholds": {"mode": "absolute", "steps": [
                          {"color": color, "value": value} for color, value in steps]}}
            if link:
                config["links"] = [{"title": "Open hospital dashboard", "url": link}]
            self.add({"type": "stat", "title": title, "datasource": SOURCE, "targets": [target],
                      "fieldConfig": {"defaults": config},
                      "options": {"colorMode": "value", "graphMode": "none"}},
                     position * width, width, 4)
        self.y += 4

    def save(self, directory):
        write_json(directory / f"{self.uid}.json", {
            "uid": self.uid, "title": self.title, "schemaVersion": 39, "timezone": "browser",
            "refresh": "30s", "time": {"from": "now-1h", "to": "now"}, "panels": self.panels})


def render(hospitals, output, publish):
    hosts = {}
    targets = []
    host_lines = []
    for hospital_id, hospital in sorted(hospitals.items(), key=lambda item: int(item[0])):
        hosts[f"hospital_{hospital_id}"] = {
            "ansible_host": hospital["ip"], "ansible_user": "labadmin",
            "hospital_id": hospital_id, "hospital_name": hospital["name"],
            "hospital_hostname": hospital["hostname"], "hospital_gateway": hospital["gateway"],
            "hospital_serial": hospital["serial"]}
        host_lines.append(f'{hospital["ip"]} {hospital["hostname"]}\n')
        targets.append({"targets": [f'{hospital["ip"]}:9100'],
                        "labels": {"hospital_id": hospital_id, "hospital": hospital["name"]}})
    write_json(output / "inventory.json", {"all": {"children": {"hospitals": {"hosts": hosts}}}})
    atomic_write(output / "hosts.fragment", "".join(host_lines))
    if not publish:
        return

    template = json.loads((ROOT / "monitoring/templates/metrics.json").read_text())
    dashboards = output / "dashboards"
    dashboards.mkdir(parents=True, exist_ok=True)
    # The private .local parent protects host access. The bind mounts need to be
    # traversable by the non-root monitoring users inside their containers.
    for directory in (output, dashboards):
        directory.chmod(0o755)
    fleet = Dashboard("hospital-fleet", "All Hospitals")
    fleet.stats([("Active hospitals", str(len(hospitals)), "short", "neutral"),
                 ("Healthy scrapes", 'sum(up{job="hospitals"} == bool 1) or vector(0)', "short", "neutral"),
                 ("Failed scrapes", 'sum(up{job="hospitals"} == bool 0) or vector(0)', "short", "neutral")])
    for hospital_id, hospital in hospitals.items():
        uid = f"hospital-{hospital_id}"
        fleet.row(hospital["name"])
        fleet.stats(template["summary"], hospital_id, f"/d/{uid}")
        dashboard = Dashboard(uid, hospital["name"])
        dashboard.stats(template["summary"], hospital_id)
        for section, metrics in template["sections"]:
            dashboard.row(section)
            dashboard.metrics(metrics, hospital_id)
        dashboard.save(dashboards)
    fleet.save(dashboards)
    for path in dashboards.glob("hospital-*.json"):
        match = re.fullmatch(r"hospital-(\d+)", path.stem)
        if match and match[1] not in hospitals:
            path.unlink()
    write_json(output / "targets.json", targets)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("hospitals", type=Path)
    parser.add_argument("output", type=Path)
    parser.add_argument("--publish-monitoring", action="store_true")
    args = parser.parse_args()
    render(json.loads(args.hospitals.read_text()), args.output, args.publish_monitoring)
