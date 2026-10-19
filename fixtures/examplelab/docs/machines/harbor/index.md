# harbor

The storage server. Every share, every container that has to be up all the time, and the
mirror of the model archive live here. If harbor is down, the dashboard, search, git and the
media library are down with it; the GPU boxes keep serving, but anything that reads its
weights from the archive cannot load a new model until harbor is back.

| | |
|---|---|
| Address | `192.0.2.10` (DHCP reservation on the router) |
| Login | `root`, keys only (see [Reaching it](reaching-it.md)) |
| OS | the storage OS on a USB boot stick, version pinned in [Rebuild](rebuild.md) |
| CPU / RAM | 8 cores, 64 GB ECC |
| Array | one parity drive and four data drives, all 18 TB |
| Cache pool | 2x 2 TB NVMe, mirrored |
| UPS | the rack UPS, USB to harbor; harbor is the NUT server for the rack |
| Rack | storage rack, slot 4U-7U |

## What runs here

- **The dashboard** on port 3000. It is the first page anyone opens; it links everything else.
- **Search**, the self-hosted metasearch, on port 18080. The agents use it for web lookups
  through its JSON endpoint; people use the same port in a browser.
- **Git**, the self-hosted forge, on port 3300, with pull mirrors of every upstream repo the lab
  depends on.
- **The media server** on port 8096.
- **MQTT** on port 1883, for the house devices on the IoT network.

All of them are containers; the list with images and volumes is on [Containers](containers.md).

## Shares

Five user shares: `archive`, `media`, `backups`, `scratch` and `appdata`. Sizes, export rules
and who mounts what are on [Shares](shares.md). The model archive is the `archive` share; it is
read-only to every client except osprey, which runs the download queue.

## Backups

harbor sends its appdata and the flash config to plover in the weekly backup run, Sundays at
03:00. The run, its retention and how to restore are on [Backups](backups.md).

## Power

harbor draws about 95 W idle with the drives spun down and 160 W during a parity check. It
shuts itself down when the UPS reports 30% battery left, and it tells the other rack machines
to go first. See [Power](power.md).

## Pages

- [Reaching it](reaching-it.md)
- [Rebuild](rebuild.md)
- [Containers](containers.md)
- [Shares](shares.md)
- [Backups](backups.md)
- [Power](power.md)
- [Peripherals](peripherals.md)
