# harbor's backups

harbor backs up to plover, the backup NAS, in one weekly run: Sundays at 03:00. The run is a
container job on harbor (`appdata/backup-job`), not a plover pull.

## What goes

| What | To on plover | Kept |
|---|---|---|
| The flash drive's `config/` | `harbor-flash/<date>/` | 12 weekly copies |
| `appdata` (every container's data) | `harbor-appdata/` (snapshot per run) | 12 weekly snapshots |
| The dashboard YAML and container templates | inside the flash copy | as above |

The `archive` and `media` shares are **not** backed up. The archive can be downloaded again
from its recorded source repos; media is backed up by its owners.

## How long it takes

About 25 minutes for appdata (180 GB, mostly unchanged; the job copies only changed files) and
under a minute for the flash drive.

## Checking it ran

The job writes one line per run to `appdata/backup-job/runs.log` and sends a notification to
the lab channel. No message by Sunday 04:00 means the run failed or did not start.

## Restoring

1. On plover, find the snapshot: `harbor-appdata` holds one per weekly run, named by date.
2. Stop the container whose data is being restored.
3. Copy its folder back to `appdata/<container>` on harbor over SSH from plover.
4. Start the container and check its tile on the dashboard.

For the flash drive, see [Rebuild](rebuild.md), step 1.

## Retention

12 weekly copies, so about three months back. Older snapshots are pruned by plover's own
retention task after each run.
