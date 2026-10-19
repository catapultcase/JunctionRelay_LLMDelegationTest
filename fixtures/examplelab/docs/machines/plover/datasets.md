# plover's datasets

| Dataset | Holds | Retention |
|---|---|---|
| `harbor-flash` | harbor's flash config, one folder per weekly run | 12 copies |
| `harbor-appdata` | harbor's appdata, one snapshot per weekly run | 12 snapshots |
| `router` | the router's config backups, copied by hand | all |

Snapshots are taken by plover's own task right after harbor's weekly run lands, Sundays at
about 03:30, and pruned to 12 by the same task.

## Scrubs

The pool scrubs on the 15th of each month at 01:00, about six hours.

## Space

About 2.6 TB used of 16 TB. The appdata snapshots are small because they share unchanged
blocks.
