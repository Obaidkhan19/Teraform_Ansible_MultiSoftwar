#!/usr/bin/env python3
"""Print a proposed hosts file, replacing the project-owned block."""
from pathlib import Path
import re

begin = "# BEGIN multi-hospital-lab"
end = "# END multi-hospital-lab"
existing = Path("/etc/hosts").read_text()
fragment = Path(".local/generated/hosts.fragment").read_text()
if existing.count(begin) != existing.count(end) or existing.count(begin) > 1:
    raise SystemExit("Unexpected project block in /etc/hosts")
pattern = re.compile(rf"^{re.escape(begin)}\n.*?^{re.escape(end)}\n?", re.M | re.S)
remaining = pattern.sub("", existing)
if begin in remaining or end in remaining:
    raise SystemExit("Malformed project block in /etc/hosts")
names = {line.split()[1] for line in fragment.splitlines()}
for line in remaining.splitlines():
    if names.intersection(line.split("#")[0].split()[1:]):
        raise SystemExit("Hospital hostname already exists outside the managed block")
print(remaining, end="" if remaining.endswith("\n") else "\n")
if fragment:
    print(f"{begin}\n{fragment}{end}")
