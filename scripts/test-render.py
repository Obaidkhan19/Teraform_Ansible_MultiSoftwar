#!/usr/bin/env python3
"""Exercise monitoring file membership, cleanup and stable IDs with synthetic fixtures."""
import json
import tempfile
from pathlib import Path

from render import ROOT, render

catalog = json.loads((ROOT / "hospitals.json").read_text())


def fixture(hospital_id, hospital):
    return dict(hospital, gateway=f"10.80.{hospital_id}.1", bridge=f"mhlab{hospital_id}",
                serial=f"mhlab-data-{hospital_id}")


initial = {key: fixture(key, value) for key, value in catalog.items() if value["status"] == "active"}
third = fixture("3", dict(catalog["1"], name="Hospital 3", hostname="hospital3.lab.test",
                         ip="10.80.3.10", subnet="10.80.3.0/24"))
with tempfile.TemporaryDirectory() as directory:
    output = Path(directory)
    with_third = dict(initial, **{"3": third})
    render(with_third, output, True)
    dashboard = output / "dashboards/hospital-3.json"
    assert json.loads(dashboard.read_text())["uid"] == "hospital-3"
    third["name"] = "Hospital 3 updated"
    render(with_third, output, True)
    assert json.loads(dashboard.read_text())["title"] == "Hospital 3 updated"
    foreign = output / "dashboards/other.json"
    foreign.write_text("{}")
    remaining = {key: value for key, value in initial.items() if key != "3"}
    render(remaining, output, True)
    assert not dashboard.exists() and foreign.exists()
    assert {target["labels"]["hospital_id"] for target in json.loads(
        (output / "targets.json").read_text())} == set(remaining)
    assert "Hospital 3 updated" not in (output / "dashboards/hospital-fleet.json").read_text()
    render(with_third, output, True)
    assert json.loads(dashboard.read_text())["uid"] == "hospital-3"
print("Hospital 3 add, update, retire and reactivate passed in generated monitoring files.")
