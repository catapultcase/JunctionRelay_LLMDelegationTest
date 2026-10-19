# harbor's peripherals

| Port | Device |
|---|---|
| Rear USB 2.0 (left) | the boot flash drive |
| Rear USB 2.0 (right) | the UPS |
| Rear USB 3.0 | spare |
| HDMI | the rack's console monitor, when needed |
| 1x 2.5G RJ45 | the core switch, port 3 |
| 1x 10G SFP+ | the core switch, SFP+ port 1 |

The 10G link carries the shares; the 2.5G link is management only and is the one the router's
reservation is bound to. If the 10G link drops, the shares fall back to the 2.5G path and the
GPU boxes load weights at about a quarter of the speed.

## Drives

| Bay | Drive | Role |
|---|---|---|
| 1 | 18 TB | parity |
| 2-5 | 18 TB each | data 1-4 |
| M.2 1-2 | 2 TB NVMe each | cache pool (mirror) |

Bays are numbered top to bottom. A drive's serial number and bay are in the storage OS's main
page; the bay labels on the case match.

## The console

The keyboard on top of the rack and the HDMI cable hanging behind it. The console monitor is
shared with osprey; move the cable.
