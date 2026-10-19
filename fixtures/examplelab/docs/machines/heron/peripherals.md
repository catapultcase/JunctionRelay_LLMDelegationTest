# heron's peripherals

| Port | Device |
|---|---|
| Rear USB-A 1 | the UPS's second USB port (heron is a NUT client, not the server) |
| Rear USB-A 2 | the console keyboard, when needed |
| 1x 2.5G RJ45 | the core switch, port 6 |
| 1x 10G SFP+ | the core switch, SFP+ port 2 |
| DisplayPort 1 | the console monitor |
| HDMI | the dummy plug |

## Power reading

The PSU reports its draw over USB to a small daemon that writes the reading every 5 seconds
to `/run/psu/watts`. The dashboard shows the same as % of 1000 W, the PSU's rating, so 60% on
the tile means 600 W at the wall side of the PSU.

## Fans

Three case fans on the board's headers, curve set in the BIOS: 30% below 50 degrees, 100% at
80. The card's own fans follow the card. Under a long run heron's card sits at 71 degrees.
