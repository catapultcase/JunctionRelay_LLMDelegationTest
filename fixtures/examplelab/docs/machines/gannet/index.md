# gannet

The build box: an old workstation that builds the lab's images and binaries, so the servers never compile anything themselves.

| | |
|---|---|
| Address | at `192.0.2.90` (DHCP reservation on the router) |
| Login | `ops` |
| OS | Linux, the current LTS release |
| CPU / RAM | 16 cores, 128 GB |
| GPU | an old 12 GB card, for CUDA builds only |
| Disk | 2 TB NVMe plus a 4 TB HDD for build caches |
| Network | core switch, port 11 |
| Where | under the office desk |

## Pages

- [Reaching it](reaching-it.md)
- [Builds](builds.md)
- [Rebuild](rebuild.md)
- [Peripherals](peripherals.md)
- [Power](power.md)
