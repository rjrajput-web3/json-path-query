# json-path-query

Query a JSON document with a simple dot path. Stdlib-only Python CLI, no dependencies.

## What it does

Reads JSON from a file (or stdin with `-`) and prints the value at a dot path.
A path segment that is an integer indexes a list; any other segment is a
dict key. Strings print raw; every other value prints as compact JSON.

## How to run

```sh
python json_path_query.py data.json user.name
cat data.json | python json_path_query.py - user.tags.1
python json_path_query.py data.json --keys user
python json_path_query.py data.json --count user.tags
```

## Example

Given `data.json`:

```json
{"user": {"name": "Rohit", "tags": ["python", "automation"], "score": 42}, "active": true}
```

```sh
$ python json_path_query.py data.json user.name
Rohit

$ python json_path_query.py data.json user.tags.1
automation

$ python json_path_query.py data.json user.score
42

$ python json_path_query.py data.json active
true

$ python json_path_query.py data.json --keys user
name
tags
score

$ python json_path_query.py data.json --count user.tags
2
```

## Exit codes

- `0` — value found
- `1` — path not found (missing key, out-of-range index, wrong type)
- `2` — bad input (missing file, invalid JSON, bad usage)
