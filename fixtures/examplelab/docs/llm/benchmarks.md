# Benchmarks

The bench queue on osprey runs the suites; results go to the lab's ledger, and nothing is
copied into these pages except the summary below.

| Box | Prefill at 4K | Decode at 4K |
|---|---|---|
| the pair | about 1,700 tokens/s | about 55 tokens/s |
| heron | about 2,200 tokens/s | about 38 tokens/s |
| kestrel | about 2,800 tokens/s | about 100 tokens/s |

## Rules

- A number is measured here or it is not on this page.
- A benchmark that ran on the CPU by accident is discarded; the queue checks the GPU is in use
  after every model load.
- The speed suite measures cold: no prompt cache.
