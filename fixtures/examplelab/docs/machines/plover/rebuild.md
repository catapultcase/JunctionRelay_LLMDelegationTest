# Rebuilding plover

1. Install the backup NAS's OS from the installer image. User `backup_admin`.
2. Network: DHCP. The router hands out the reservation for `192.0.2.60`; if the board changed, update the reservation's
   MAC on the router first and delete the old lease.
3. Add the SSH keys of osprey, finch and gannet; turn password login off.
4. Restore the config for its role from the lab's config repo, under `plover/`.
5. Check the role works: see [Datasets](datasets.md).

## After the rebuild

- Replace plover's old host key on every client that connects to it.
- If plover is on a UPS, check it shows as a NUT client on harbor.
