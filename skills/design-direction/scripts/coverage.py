#!/usr/bin/env python3
import argparse
from collections import Counter
from decimal import Decimal, InvalidOperation
import json
from pathlib import Path


MAX_BYTES = 5 * 1024 * 1024
STATES = ("comparable", "not_comparable", "unknown")


class InvalidSample(Exception):
    pass


def unique_properties(pairs):
    properties = dict(pairs)
    if len(properties) != len(pairs):
        raise InvalidSample("JSON objects must have unique property names.")
    return properties


def reject_constant(_):
    raise InvalidSample("Use standard JSON numbers.")


def read_sample(path):
    try:
        if not path.is_file():
            raise InvalidSample("Use a readable local regular file.")
        with path.open("rb") as sample:
            raw = sample.read(MAX_BYTES + 1)
    except OSError:
        raise InvalidSample("Use a readable local regular file.") from None
    if len(raw) > MAX_BYTES:
        raise InvalidSample("Use a sample of at most 5 MiB.")
    try:
        rows = json.loads(
            raw.decode("utf-8"),
            object_pairs_hook=unique_properties,
            parse_float=Decimal,
            parse_constant=reject_constant,
        )
    except (ValueError, InvalidOperation, RecursionError):
        raise InvalidSample("Use a UTF-8 JSON array of objects.") from None
    if not isinstance(rows, list):
        raise InvalidSample("Use a UTF-8 JSON array of objects.")
    return rows


def summarize(rows, key_field, field, state_field):
    observations = {}
    conflicts = set()
    for row in rows:
        if not isinstance(row, dict):
            raise InvalidSample("Every sample row must be an object.")
        key = row.get(key_field)
        if not isinstance(key, str) or not key.strip():
            raise InvalidSample("Every row needs a nonblank string key.")
        value = row.get(field)
        if isinstance(value, (dict, list)):
            raise InvalidSample("Use a scalar for the measured field.")
        state = row.get(state_field) if state_field else None
        if state is None:
            state = "unknown"
        if state not in STATES:
            raise InvalidSample("Use comparable, not_comparable, or unknown as the state.")
        if state == "comparable" and value is None:
            raise InvalidSample("A comparable row needs a field value.")
        observation = (isinstance(value, bool), value, state)
        if observations.setdefault(key, observation) != observation:
            conflicts.add(key)

    presence = Counter()
    comparability = Counter()
    for key, (_, value, state) in observations.items():
        if key in conflicts:
            continue
        presence["missing" if value is None else "present"] += 1
        comparability[state] += 1

    result = {
        "rows": len(rows),
        "unique_records": len(observations),
        "duplicate_rows": len(rows) - len(observations),
        "conflicting_records": len(conflicts),
        "presence": {name: presence[name] for name in ("present", "missing")},
    }
    if state_field:
        result["comparability"] = {name: comparability[name] for name in STATES}
    return result


def main():
    parser = argparse.ArgumentParser(description="Count field coverage in one sanitized cohort.")
    parser.add_argument("sample", type=Path)
    parser.add_argument("--key", required=True, help="Field holding the local record key.")
    parser.add_argument("--field", required=True, help="Field to measure.")
    parser.add_argument("--state", help="Field holding the explicit comparability state.")
    args = parser.parse_args()
    fields = [args.key, args.field]
    if args.state is not None:
        fields.append(args.state)
    if any(not field.strip() for field in fields) or len(set(fields)) != len(fields):
        parser.error("Choose distinct, nonblank field names.")
    try:
        result = summarize(read_sample(args.sample), args.key, args.field, args.state)
    except InvalidSample as error:
        parser.exit(1, f"coverage: {error}\n")
    print(json.dumps(result, indent=2))


if __name__ == "__main__":
    main()
