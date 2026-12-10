#!/usr/bin/env python3
"""Validate the generated database against the JSON Schema."""

from __future__ import annotations

import json
import sys
from pathlib import Path

try:
    import jsonschema
except ImportError:  # pragma: no cover
    print("jsonschema is required: python3 -m pip install jsonschema", file=sys.stderr)
    raise SystemExit(2)

ROOT = Path(__file__).resolve().parent.parent
SCHEMA = ROOT / "schemas/free-yoga-db-plusplus.schema.json"
DATABASE = ROOT / "generated/free-yoga-db-plusplus.preview.json"


def main() -> None:
    schema = json.loads(SCHEMA.read_text())
    db = json.loads(DATABASE.read_text())
    validator = jsonschema.Draft202012Validator(schema)
    errors = sorted(validator.iter_errors(db), key=lambda e: list(e.path))
    if errors:
        for error in errors[:50]:
            path = "/".join(str(p) for p in error.path)
            print(f"{path or '<root>'}: {error.message}", file=sys.stderr)
        print(f"{len(errors)} schema error(s)", file=sys.stderr)
        raise SystemExit(1)
    print(f"Schema OK: {DATABASE}")
    print(f"Schema: {SCHEMA}")


if __name__ == "__main__":
    main()
