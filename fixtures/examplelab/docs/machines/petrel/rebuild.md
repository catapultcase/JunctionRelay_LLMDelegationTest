# Rebuilding petrel

1. Install Linux, a media-centre distribution from the installer image. User `lab`.
2. Network: DHCP. The router hands out the reservation for `192.0.2.95`; if the board changed, update the reservation's
   MAC on the router first and delete the old lease.
3. Add the SSH keys of osprey, finch and gannet; turn password login off.
4. Restore the config for its role from the lab's config repo, under `petrel/`.
5. Check the role works: see [Media](media.md).

## After the rebuild

- Replace petrel's old host key on every client that connects to it.
- If petrel is on a UPS, check it shows as a NUT client on harbor.
