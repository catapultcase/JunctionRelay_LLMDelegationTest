# osprey's scripts

The scripts that run on osprey, the coordinator. Masters are in the lab's config repo under
`osprey/`; osprey runs copies, deployed by `deploy.sh`.

| Script | What | When |
|---|---|---|
| `download-queue.sh` | pulls new model weights into harbor's archive | on demand, one at a time |
| `bench-queue.sh` | runs the benchmark suites against the serving boxes | on demand, detached |
| `escalation.sh` | the one door to a cloud model, behind the kill switch | when the agent asks |
| `recap-day.sh` | writes the agent's day summary | 23:30 daily |
| `consolidate.sh` | folds day summaries into long-term memory | 23:45 daily |
| `health.sh` | checks every box answers | every 10 minutes |
| `prune-results.sh` | deletes bench outbox files older than 90 days | Mondays 05:00 |

## Pages

- [Download queue](download-queue.md)
- [Bench queue](bench-queue.md)
- [Escalation](escalation.md)
- [Memory](memory.md)
- [Health checks](health.md)
- [Scheduling](scheduling.md)
- [Deploying](deploying.md)
