#!/usr/bin/env python3
"""Query a JSON document with a simple dot path.

Reads JSON from a file (or stdin with "-") and prints the value at PATH.
A path segment that is an integer indexes a list; any other segment is a
dict key. Strings print raw; every other value prints as compact JSON.

Usage:
    python json_path_query.py data.json user.name
    cat data.json | python json_path_query.py - user.tags.1
    python json_path_query.py data.json --keys user
    python json_path_query.py data.json --count user.tags

Exit codes: 0 found, 1 path not found, 2 bad input (missing file, bad JSON,
bad usage).
"""

import json
import sys


def parse_path(path):
    """Split 'a.b.0.c' into ['a', 'b', 0, 'c']."""
    parts = []
    for seg in path.split("."):
        if seg == "":
            raise ValueError("empty path segment in %r" % path)
        try:
            parts.append(int(seg))
        except ValueError:
            parts.append(seg)
    return parts


def lookup(data, parts):
    """Walk data along parts; raise KeyError/IndexError/TypeError on miss."""
    cur = data
    for part in parts:
        if isinstance(part, int):
            if not isinstance(cur, list):
                raise TypeError("segment %r needs a list, got %s"
                                % (part, type(cur).__name__))
            cur = cur[part]  # IndexError on out-of-range
        else:
            if not isinstance(cur, dict):
                raise TypeError("segment %r needs an object, got %s"
                                % (part, type(cur).__name__))
            cur = cur[part]  # KeyError on missing key
    return cur


def load_json(source):
    if source == "-":
        text = sys.stdin.read()
    else:
        try:
            with open(source, "r", encoding="utf-8") as fh:
                text = fh.read()
        except OSError as exc:
            print("error: cannot read %s: %s" % (source, exc), file=sys.stderr)
            sys.exit(2)
    try:
        return json.loads(text)
    except json.JSONDecodeError as exc:
        print("error: invalid JSON: %s" % exc, file=sys.stderr)
        sys.exit(2)


def print_value(value):
    if isinstance(value, str):
        print(value)
    else:
        print(json.dumps(value, separators=(",", ":")))


def main(argv):
    if len(argv) < 3:
        print(__doc__.strip().split("\n\n")[0], file=sys.stderr)
        print("usage: json_path_query.py FILE PATH | FILE --keys PATH | "
              "FILE --count PATH", file=sys.stderr)
        return 2
    source, arg1 = argv[1], argv[2]
    mode = "get"
    path = arg1
    if arg1 in ("--keys", "--count"):
        mode = arg1[2:]
        if len(argv) < 4:
            print("error: %s needs a PATH" % arg1, file=sys.stderr)
            return 2
        path = argv[3]
    try:
        parts = parse_path(path)
    except ValueError as exc:
        print("error: %s" % exc, file=sys.stderr)
        return 2
    data = load_json(source)
    try:
        value = lookup(data, parts)
    except (KeyError, IndexError, TypeError) as exc:
        print("error: path %r not found: %s" % (path, exc), file=sys.stderr)
        return 1
    if mode == "keys":
        if not isinstance(value, dict):
            print("error: --keys needs an object at %r" % path,
                  file=sys.stderr)
            return 1
        for key in value:
            print(key)
    elif mode == "count":
        if not isinstance(value, (list, dict)):
            print("error: --count needs a list or object at %r" % path,
                  file=sys.stderr)
            return 1
        print(len(value))
    else:
        print_value(value)
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv))
