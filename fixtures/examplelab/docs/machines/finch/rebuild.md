# Rebuilding finch

1. Install Linux, a desktop distribution from the installer image. User `lab`.
2. Network: DHCP. The router hands out the reservation for `192.0.2.50`; if the board changed, update the reservation's
   MAC on the router first and delete the old lease.
3. Add the SSH keys of osprey, finch and gannet; turn password login off.
4. Restore the config for its role from the lab's config repo, under `finch/`.
5. Check the role works: see [Clients](clients.md).

## After the rebuild

- Replace finch's old host key on every client that connects to it.
- If finch is on a UPS, check it shows as a NUT client on harbor.
