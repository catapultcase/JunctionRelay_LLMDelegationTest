# harbor's shares

| Share | Size used | Export | Mounted by |
|---|---|---|---|
| `archive` | 41 TB of 72 TB | SMB, read-only except osprey | heron, kestrel, wren, osprey |
| `media` | 9 TB | SMB, read-only | petrel, the media container |
| `backups` | 3 TB | SMB, private | finch, gannet |
| `scratch` | 200 GB | SMB, read-write | anyone |
| `appdata` | 180 GB | not exported | the containers only |

The array is one parity drive and four data drives of 18 TB, so 72 TB of usable space. The
`archive` share fills it fastest; at the current rate it reaches 90% in about five months.

## archive

The model archive: one folder per model, each with its source repo recorded in a `.hf-repo`
file. osprey is the only writer, through the download queue. Everyone else mounts it read-only,
so a client cannot delete weights by accident.

The GPU boxes mount it at boot over SMB 3. A GPU box that boots before harbor gets an empty
mount point; its mount unit retries every 60 seconds until harbor answers.

## media

Films and music. Read-only to every client; the media container is the only thing that writes
metadata, and it writes to `appdata`, not the share.

## backups

Per-person laptop backups, written by each laptop's backup tool. These are not the lab's
backups; the lab's own run goes from harbor to plover (see [Backups](backups.md)).

## scratch

Anything temporary. Files older than 30 days are deleted by a cron job every Monday at 04:00.

## Permissions

One SMB user per machine, named after it (`heron`, `kestrel`, `osprey` ...). A machine's
password lives in that machine's mount config and nowhere else.
