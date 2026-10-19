# Rebuilding kestrel

1. Install Windows 11 from the installer image. User `lab`.
2. Network: DHCP. The router hands out reserved `192.0.2.21`; if the board changed, update the reservation's
   MAC on the router first and delete the old lease.
3. Add the SSH keys of osprey, finch and gannet; turn password login off.
4. Restore the config for its role from the lab's config repo, under `kestrel/`.
5. Check the role works: see [Serving](serving.md).

## After the rebuild

- Replace kestrel's old host key on every client that connects to it.
- If kestrel is on a UPS, check it shows as a NUT client on harbor.
