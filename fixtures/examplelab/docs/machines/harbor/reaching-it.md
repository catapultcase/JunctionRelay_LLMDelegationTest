# Reaching harbor

## SSH

```
ssh root@192.0.2.10
```

Keys only: password login is off in the storage OS's SSH settings, and the root password is
used only on the local console. The keys allowed in are the ones in `/root/.ssh/authorized_keys`,
which the storage OS rebuilds from the flash drive at every boot, so a key added by hand to
the file is gone after a restart. Add keys through the web UI (Users, root, SSH keys) instead.

Which machines have a key: osprey (the coordinator), finch (the laptop) and gannet (the build
box). The GPU boxes do not, and should not: nothing on them needs a shell on the storage server.

## Web UI

`https://192.0.2.10` - the storage OS's own UI, on the default HTTPS port. It is reachable from
the LAN only; the router does not forward it, and the VPN gives access to the LAN as if local.

## Services

| Service | URL |
|---|---|
| Dashboard | `http://192.0.2.10:3000` |
| Search | `http://192.0.2.10:18080` |
| Git | `http://192.0.2.10:3300` |
| Media | `http://192.0.2.10:8096` |
| MQTT | `192.0.2.10:1883` (IoT network only, via the router's rule) |

## The console

When the network is down, the console is the HDMI port on the back and the USB keyboard that
lives on top of the rack. The storage OS prints its address on the console at boot; if it shows
an address other than `192.0.2.10`, the reservation on the router has been lost (see
[the router page](../../network/router.md)).

## From outside

Through the VPN only. Once connected, the addresses above work unchanged. There is no port
forward to harbor, and there never should be one.
