#!/usr/bin/env python3
"""Compare two normalized JSON snapshots by table, row key and field."""
import argparse
import json
import sys
from pathlib import Path


def index_rows(rows, key):
    if not isinstance(rows, list):
        raise ValueError("a table must contain a list of rows")
    result = {}
    for row in rows:
        if not isinstance(row, dict) or key not in row:
            raise ValueError(f"missing row key {key}")
        identity = row[key]
        if type(identity) not in (str, int):
            raise ValueError(f"row key {key} must be a string or integer")
        if identity in result:
            raise ValueError(f"duplicate row key in {key}")
        result[identity] = json.dumps(row, sort_keys=True, allow_nan=False)
    return result


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("expected", type=Path)
    parser.add_argument("actual", type=Path)
    parser.add_argument("--key", default="id", help="common row identifier in each export")
    args = parser.parse_args()
    different = False
    try:
        expected, actual = (json.loads(p.read_text()) for p in (args.expected, args.actual))
        if not isinstance(expected, dict) or not isinstance(actual, dict):
            raise ValueError("each snapshot must map table names to lists of rows")
        if not expected:
            raise ValueError("expected snapshot must include a table")
        for table in sorted(expected.keys() | actual.keys()):
            if table not in expected or table not in actual:
                print(f"{table}: table missing from one export")
                different = True
                continue
            left = index_rows(expected[table], args.key)
            right = index_rows(actual[table], args.key)
            missing = len(left.keys() - right.keys())
            extra = len(right.keys() - left.keys())
            changed = sum(left[k] != right[k] for k in left.keys() & right.keys())
            print(f"{table}: {len(left)} expected, {len(right)} actual, {missing} missing, {extra} extra, {changed} changed")
            different |= bool(missing or extra or changed)
    except (OSError, ValueError) as exc:
        print(f"Cannot compare snapshots: {exc}", file=sys.stderr)
        return 2
    return int(different)


if __name__ == "__main__":
    sys.exit(main())
