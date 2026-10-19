# wren (the accelerator pair)

The accelerator pair: two identical boxes joined by a direct cable, serving one large model as a pair. The head (`192.0.2.40`) serves the API; the worker (`192.0.2.41`) only computes.

| | |
|---|---|
| Address | **`192.0.2.40`** (head; DHCP reservation on the router) |
| Login | `ops` |
| OS | the vendor's Linux image, fully updated |
| Each box | a 128 GB unified-memory accelerator, 4 TB NVMe |
| Link | one direct 200G cable between the two |
| Head | `192.0.2.40` |
| Worker | `192.0.2.41` |
| Network | core switch, ports 7 (head) and 8 (worker) |
| Where | the LLM rack, shelves 1-2 |

## Pages

- [Reaching it](reaching-it.md)
- [The pair](pair.md)
- [Rebuild](rebuild.md)
- [Peripherals](peripherals.md)
- [Power](power.md)
