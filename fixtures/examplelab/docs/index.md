# The lab

The documentation for a small home lab: a storage server, an always-on GPU server, an
accelerator pair serving the main model, a coordinator that runs the assistant, and the
clients and house devices around them.

## Where to start

- [Machines](machines/index.md): every box, its address, how to reach and rebuild it.
- [The network](network/index.md): subnets, addresses, the router.
- [osprey's scripts](scripts/osprey/index.md): the queues, escalation, memory, health checks.
- [OpenCode](opencode.md): the coding client and its providers.
- [Models](llm/models.md) and [benchmarks](llm/benchmarks.md).
- [Conventions](meta/conventions.md) for writing these pages.

## The short version

| Need | Go to |
|---|---|
| A model API | the pair, `http://192.0.2.40:8888/v1` |
| Search | `http://192.0.2.10:18080` |
| The dashboard | `http://192.0.2.10:3000` |
| The router | `https://192.0.2.1` |
