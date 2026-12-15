# Pipeline Critical Path

Compute earliest build-stage times and the critical path through a dependency graph.

![Sample run from Pipeline Critical Path](docs/demo.webp)

## Run

Install Python 3.11 or newer. Run these commands from the repository root.

```sh
python app.py sample.json
```

Replace `sample.json` with a JSON file following the same structure. The app prints a JSON report to standard output.

Each stage has a unique id, nonnegative seconds, and an after array of stage IDs. Timing assumes unlimited workers and no resource contention. Cyclic or missing dependencies are rejected.

Use scheduleFlexibility to find work that can move without extending the pipeline. Each entry shows the latest start and finish, in seconds from the beginning, and the slack before that stage starts to delay the overall completion time. A zero-slack stage can be part of a tied critical path.

## Verify

Run `python check.py` with Python 3.11 or newer after the build step when applicable. The check exercises the bundled scenario and boundary cases through the command-line interface.
