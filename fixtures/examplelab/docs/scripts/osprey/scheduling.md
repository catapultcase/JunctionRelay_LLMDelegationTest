# Scheduling on osprey

Everything that runs on a timer, in one place.

| Time | Job |
|---|---|
| every 10 minutes | `health.sh` |
| 23:30 daily | `recap-day.sh` |
| 23:45 daily | `consolidate.sh` |
| Mondays 05:00 | `prune-results.sh` |

On other boxes, for reference: harbor's weekly backup run (Sundays 03:00), harbor's parity check
(first Monday of the month, 02:00), the scratch share's cleanup (Mondays 04:00).

## Why cron and not systemd timers

The jobs are user jobs under `ops` and none of them needs ordering or dependencies. A crontab
is one file to read; that won.

## Time zone

osprey runs on local time. The day summary uses the local date, so a conversation after
midnight belongs to the next day's summary.
