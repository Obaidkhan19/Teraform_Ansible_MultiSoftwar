#!/usr/bin/env python3
"""Verify a SQLite backup and optionally restore it to a new local file."""
import argparse
import sqlite3
from contextlib import closing
from pathlib import Path


def verify(database, hospital_id):
    if database.execute("PRAGMA integrity_check").fetchall() != [("ok",)]:
        raise SystemExit("SQLite integrity check failed")
    if database.execute("SELECT id FROM hospital WHERE slot=1").fetchall() != [(hospital_id,)]:
        raise SystemExit("SQLite backup belongs to a different hospital")


parser = argparse.ArgumentParser(description=__doc__)
parser.add_argument("backup", type=Path)
parser.add_argument("hospital_id")
parser.add_argument("--restore-to", type=Path)
args = parser.parse_args()
source = args.backup.resolve().as_uri() + "?mode=ro"
with closing(sqlite3.connect(source, uri=True)) as backup:
    verify(backup, args.hospital_id)
    if args.restore_to:
        args.restore_to.touch(mode=0o600, exist_ok=False)
        with closing(sqlite3.connect(args.restore_to)) as restored:
            backup.backup(restored)
            verify(restored, args.hospital_id)
        print(f"Restored and verified {args.restore_to}")
