# The network

One flat LAN for the machines, a separate network for the house devices, and a guest network.
The router does routing, DHCP, DNS and the firewall; the core switch is unmanaged-in-practice
(VLANs only, no routing).

| Network | VLAN | Subnet | Gateway | DHCP range |
|---|---|---|---|---|
| LAN | 1 (untagged) | `192.0.2.0/24` | `192.0.2.1` | `.200` - `.240` |
| IoT | 30 | `198.51.100.0/24` | `198.51.100.1` | `.100` - `.200` |
| Guest | 40 | `203.0.113.0/24` | `203.0.113.1` | `.100` - `.200` |

## Addresses on the LAN

Every machine has a DHCP reservation on the router; nothing sets a static address on itself.

| Machine | Address |
|---|---|
| router | `192.0.2.1` |
| core switch | `192.0.2.2` |
| access point | `192.0.2.3` |
| harbor | `192.0.2.10` |
| heron | `192.0.2.20` |
| kestrel | `192.0.2.21` |
| osprey | `192.0.2.30` |
| wren (head, worker) | `192.0.2.40`, `192.0.2.41` |
| finch | `192.0.2.50` |
| plover | `192.0.2.60` |
| egret | `192.0.2.70` |
| tern | `192.0.2.80` |
| gannet | `192.0.2.90` |
| petrel | `192.0.2.95` |
| merlin | `192.0.2.100` |

## Rules between networks

- IoT reaches harbor's MQTT (`192.0.2.10:1883`) and tern's API (`192.0.2.80:8123`), nothing else.
- Guest reaches the internet only.
- The LAN reaches everything.

## Maintenance windows

The weekly backup run (Sundays at 03:00, harbor to plover) moves about 20 GB across the LAN;
nothing else is scheduled then. Router and switch firmware updates go on the first Saturday of
the month, after 22:00.

## Pages

- [The router](router.md)
