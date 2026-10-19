# Machines

Every machine by its role name. The name stays with the role when the hardware changes; the
hardware is on each machine's index page.

| Machine | Role | Address |
|---|---|---|
| [harbor](harbor/index.md) | storage server, containers | `192.0.2.10` |
| [heron](heron/index.md) | always-on GPU server, support models | `192.0.2.20` |
| [kestrel](kestrel/index.md) | gaming PC, opt-in dense model | `192.0.2.21` |
| [osprey](osprey/index.md) | coordinator: agent, queues, escalation | `192.0.2.30` |
| [wren](wren/index.md) | the accelerator pair (head, worker) | `192.0.2.40`, `192.0.2.41` |
| [finch](finch/index.md) | laptop, desk client | `192.0.2.50` |
| [plover](plover/index.md) | backup NAS | `192.0.2.60` |
| [egret](egret/index.md) | hallway display | `192.0.2.70` |
| [tern](tern/index.md) | home automation | `192.0.2.80` |
| [gannet](gannet/index.md) | build box | `192.0.2.90` |
| [petrel](petrel/index.md) | living-room media PC | `192.0.2.95` |
| [merlin](merlin/index.md) | remote console | `192.0.2.100` |

## Racks

| Rack | Holds |
|---|---|
| Storage rack | harbor, osprey, plover, the core switch, the rack UPS |
| LLM rack | heron, wren (both boxes), the LLM rack's UPS |

Everything else is on a desk or a shelf.
