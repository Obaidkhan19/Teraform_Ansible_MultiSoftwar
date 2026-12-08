#!/usr/bin/env python3
"""Check that a standalone SQLite backup opens and belongs to the selected hospital."""
import sqlite3
import sys
from pathlib import Path

path = Path(sys.argv[1]).resolve().as_uri() + "?mode=ro"
with sqlite3.connect(path, uri=True) as db:
    if db.execute("PRAGMA integrity_check").fetchall() != [("ok",)]:
        raise SystemExit("SQLite integrity check failed")
    if db.execute("SELECT id FROM hospital WHERE slot=1").fetchall() != [(sys.argv[2],)]:
        raise SystemExit("SQLite backup belongs to a different hospital")
