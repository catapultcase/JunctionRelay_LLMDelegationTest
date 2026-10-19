# Results

The rounds below ran on suite version 1: the pre-public `homelab-*` cases, planted in the author's own
lab docs. They do not compare with the `lab-*` cases (version 2); the times and the lessons stand.

## 2026-10-03, homelab-quick, GLM-5.3-Flash on the pair, max thinking, one run each

| Run | Wall s | Found | Worker found | Missed |
|---|---|---|---|---|
| solo-1 | 978 | 4/5 | - | nightly |
| pris-1 | 333 | 4/5 | 3/3 | nightly |
| spark-1 | 452 | 2/5 | 2/3 | the .91 address, the .254 router address, nightly |

The first solo attempt hit the 32K output cap mid-thought and never answered; OpenCode under-counts GLM's reasoning tokens, so judge on wall time.
| free-1 (no instruction) | 703 | 3/5 | - (did not delegate, no pris check) | the .91 address, the .254 router address |
| free-1 after the AGENTS.md split rule | 486 | 2/5 | extraction (lists every value, so its 5/5 is not a find) | the .91 address, the .254 router address, nightly |

After the rule it checked pris and delegated unprompted, but read all 10 pages itself too. It saw .91 and .254 and argued them away as dual-address boxes: a judgement miss, not a delegation one. GLM finds range 2-4 of 5 across these runs, so one run per condition cannot rank quality; the times can.
