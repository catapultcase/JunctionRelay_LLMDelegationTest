# The bench queue

`bench-queue.sh` on osprey runs benchmark suites against the serving boxes, one box at a time,
in a detached tmux session named `bench`.

```
bench-queue.sh add <suite> <box> [<models>]
bench-queue.sh start
bench-queue.sh status
```

## Rules

- One run per box at a time. Runs on different boxes may overlap; they do not slow each other.
- The queue waits until the box is idle (no request in the last 5 minutes) before it starts.
- A run never starts while heron is streaming its desktop.
- Results post to the lab's ledger as each row is measured; a row that fails to post stays in
  the outbox (`results/`), and `prune-results.sh` deletes outbox files older than 90 days.

## Suites

| Suite | Measures | Typical run |
|---|---|---|
| speed | prefill and decode at depths from 4K to 256K | 20-40 minutes per model |
| agent | tool calling, looping, house rules | about 30 minutes per model |
| standard | public sets (math, science, long context) | 2-6 hours per model |

## Watching a run

`tmux attach -t bench`, then detach with the usual keys. Do not kill the session from inside;
stop a run with `bench-queue.sh stop`, which waits for the current request to end.
