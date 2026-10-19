# harbor's power

## Draw

| State | Draw |
|---|---|
| Idle, drives spun down | about 95 W |
| Idle, drives spinning | about 120 W |
| Parity check | about 160 W |

The drives spin down after 30 minutes without access.

## The UPS

The rack UPS is a 1500 VA line-interactive unit. harbor is the NUT server: the UPS's USB cable
goes into harbor, and harbor publishes its state on port 3493. The other rack machines (osprey,
plover, the switch's management) are NUT clients.

| Battery left | What happens |
|---|---|
| 50% | clients get a warning |
| 40% | osprey and plover shut down |
| 30% | harbor shuts down |

At full rack load the UPS gives about 20 minutes, so harbor goes down roughly 14 minutes into
an outage.

## Coming back

harbor's BIOS is set to power on when AC returns. The array starts on its own; the containers
start with the array. osprey and plover power on at the same time and wait for harbor's shares
before mounting.

## Parity checks

Monthly, on the first Monday at 02:00, about 30 hours. A parity check that finds errors sends
a notification and does not correct them; correcting is a manual decision.
