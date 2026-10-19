# Rebuilding osprey

1. Install Linux, the current LTS release from the installer image. User `ops`.
2. Network: DHCP. The router hands out the reservation for `192.0.2.30`; if the board changed, update the reservation's
   MAC on the router first and delete the old lease.
3. Add the SSH keys of osprey, finch and gannet; turn password login off.
4. Restore the config for its role from the lab's config repo, under `osprey/`.
5. Check the role works: see [The agent](agent.md).

## After the rebuild

- Replace osprey's old host key on every client that connects to it.
- If osprey is on a UPS, check it shows as a NUT client on harbor.
