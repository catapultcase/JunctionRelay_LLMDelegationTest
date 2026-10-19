# The router

A small fanless x86 box running the router OS. It does routing, the firewall, DHCP, DNS
(a caching resolver) and the VPN.

| | |
|---|---|
| Address | `192.0.2.1` on the LAN; the WAN side takes the ISP's DHCP lease |
| Web UI | `https://192.0.2.1` |
| SSH | `ssh admin@192.0.2.1` |
| Ports | 4x 2.5G: WAN, LAN (trunk to the core switch), two spare |

## Logging in

The web UI is where changes are made. SSH is there for reading state (`pfctl`, the DHCP lease
table) and for the console menu; do not edit config files over SSH, the UI overwrites them.

SSH uses keys; the `admin` account's password is in the password manager and is only for the
web UI.

## DHCP reservations

Services, DHCP, LAN, static mappings. Each reservation is a MAC, an address and a description.
The description names the machine's role (`harbor - storage server`), never the hardware.

A machine whose board is replaced gets a new MAC: edit its reservation, keep its address, and
delete the old lease from the lease table, or the box comes up on the old lease for a day.

## DNS

The resolver answers for the LAN on `192.0.2.1:53`. Each reservation also registers
`<name>.lab.example`, so `harbor.lab.example` resolves to `192.0.2.10`.

## The VPN

WireGuard on UDP port 51820. Each peer gets one address in `10.99.0.0/24` and is allowed to
reach the LAN. There are four peers: finch, two phones and the backup laptop.

## Firmware

Updates on the first Saturday of the month, after 22:00, from the web UI. Take a config backup
first (Diagnostics, Backup); the backup is copied to harbor's `backups` share by hand.

## When it breaks

The router has a serial console on its front port (115200 baud). With the router down, nothing
on the LAN gets a lease renewal, but reserved machines keep their addresses until their leases
expire (24 hours).
