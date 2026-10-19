# plover

The backup NAS. It holds harbor's weekly backups and the router's config backups. It runs no containers and serves nothing else.

| | |
|---|---|
| Address | at `192.0.2.60` (DHCP reservation on the router) |
| Login | `backup_admin` |
| OS | the backup NAS's OS |
| CPU / RAM | 4 cores, 16 GB ECC |
| Pool | 4x 8 TB, two mirrored pairs |
| Usable | 16 TB |
| Boot | 2x 128 GB SSD, mirrored |
| Network | core switch, port 5 |
| Where | the storage rack, bottom shelf |

## Pages

- [Reaching it](reaching-it.md)
- [Datasets](datasets.md)
- [Rebuild](rebuild.md)
- [Peripherals](peripherals.md)
- [Power](power.md)
