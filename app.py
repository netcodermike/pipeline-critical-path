import math


def analyze(payload):
    stages = payload["stages"]
    if not isinstance(stages, list) or not stages:
        raise ValueError("Provide stages")
    records = {}
    for stage in stages:
        name, seconds, dependencies = (stage[key] for key in ("id", "seconds", "after"))
        if not isinstance(name, str) or not name.strip() or name in records:
            raise ValueError("Stage IDs must be unique")
        if type(seconds) not in (int, float) or not math.isfinite(seconds) or seconds < 0:
            raise ValueError("Stage durations must be finite and nonnegative")
        if not isinstance(dependencies, list) or any(not isinstance(dependency, str) for dependency in dependencies):
            raise ValueError("Dependencies must be an array of stage IDs")
        records[name] = stage

    dependents = {name: [] for name in records}
    for name, stage in records.items():
        for dependency in stage["after"]:
            if dependency not in records:
                raise ValueError(f"Stage {name} refers to missing dependency {dependency}")
            dependents[dependency].append(name)

    complete = {}
    for first in records:
        if first in complete:
            continue
        active = {first}
        stack = [(first, iter(records[first]["after"]))]
        while stack:
            name, pending = stack[-1]
            dependency = next(pending, None)
            if dependency is not None:
                if dependency in active:
                    raise ValueError(f"Cyclic dependency involving {dependency}")
                if dependency not in complete:
                    active.add(dependency)
                    stack.append((dependency, iter(records[dependency]["after"])))
                continue
            earlier = (complete[parent] for parent in records[name]["after"])
            parent = max(earlier, key=lambda entry: entry["finish"], default=None)
            start = parent["finish"] if parent else 0
            finish = start + records[name]["seconds"]
            if not math.isfinite(finish):
                raise ValueError("Total duration is outside the supported range")
            complete[name] = {
                "id": name, "start": start, "finish": finish,
                "path": (parent["path"] if parent else []) + [name],
            }
            stack.pop()
            active.remove(name)

    last = max(complete.values(), key=lambda stage: stage["finish"])
    duration = last["finish"]
    flexibility = {}
    for name, stage in reversed(complete.items()):
        latest_finish = min((flexibility[next_stage]["latestStart"] for next_stage in dependents[name]), default=duration)
        latest_start = max(stage["start"], latest_finish - records[name]["seconds"])
        flexibility[name] = {
            "id": name, "latestStart": latest_start, "latestFinish": latest_finish,
            "slackSeconds": latest_start - stage["start"],
        }
    return {
        "durationSeconds": duration, "criticalPath": last["path"], "stages": list(complete.values()),
        "scheduleFlexibility": [flexibility[name] for name in complete],
    }


if __name__ == "__main__":
    import json
    from pathlib import Path
    import sys
    try:
        path, = sys.argv[1:]
        result = analyze(json.loads(Path(path).read_text(encoding="utf-8-sig")))
        print(json.dumps(result, ensure_ascii=True, allow_nan=False))
    except (OSError, ValueError, TypeError, KeyError, AttributeError, OverflowError) as error:
        print(f"Invalid input: {error}", file=sys.stderr)
        sys.exit(2)
