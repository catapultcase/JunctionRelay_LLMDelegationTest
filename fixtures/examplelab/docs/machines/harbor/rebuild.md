# Rebuilding harbor

The order matters: the flash drive first, then the array, then the containers. Each step ends
with a check; do not move on until it passes.

## 1. Flash drive

1. Write the storage OS image (version 7.2.1) to a new USB stick with the vendor's flash tool.
2. Copy the `config/` folder from the latest flash backup over the new stick's `config/`. The
   flash backup is on plover, in the `harbor-flash` dataset, one folder per weekly run.
3. Boot. The OS reads the drive assignments from `config/super.dat`, so the array comes up
   with every drive in its old slot.

**Check:** the web UI at `https://192.0.2.10` shows five drives assigned and none missing.

## 2. Network

The address comes from the router's reservation for harbor's MAC. If the board was replaced,
the MAC changed: update the reservation to the new MAC and keep the address `192.0.2.10`.
Do not set a static address on harbor itself; the reservation is the one place it is set.

**Check:** `ping 192.0.2.10` answers from osprey.

## 3. Array

Start the array. If the parity drive was the one replaced, a parity build starts at once and
takes about 30 hours for 18 TB; the array is usable while it runs, slower.

**Check:** all four data drives mount and the `archive` share lists its top-level folders.

## 4. Containers

The container templates are on the flash drive, so each container comes back with its old
settings from the Docker tab: dashboard (3000), search (18080), git (3300), media (8096) and
MQTT (1883). Appdata comes back from the cache pool; if the cache pool was lost too, restore
appdata from plover first (see [Backups](backups.md)).

**Check:** the dashboard opens at `http://192.0.2.10:3000` and every tile on it is green.

## 5. UPS

Plug the UPS USB cable into the rear port. The NUT settings are in the flash config; harbor is
the server and listens on port 3493 for the other rack machines.

**Check:** the UPS page shows the battery charge and a runtime estimate.

## Time it takes

About two hours of work plus the parity build, if one is needed.
