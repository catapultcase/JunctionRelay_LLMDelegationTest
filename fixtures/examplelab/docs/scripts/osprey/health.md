# Health checks

`health.sh` runs every 10 minutes from cron. For each box it checks the one thing that matters:

| Box | Check |
|---|---|
| harbor | the dashboard answers on `http://192.0.2.10:3000` |
| heron | `http://192.0.2.20:8080/v1/models` lists the dense model |
| kestrel | `http://192.0.2.21:8080/v1/models` answers (kestrel is often off; off is not an alert) |
| wren | `http://192.0.2.40:8888/v1/models` lists the pair's model |
| plover | SSH answers on `192.0.2.60` |
| tern | `http://192.0.2.80:8123` answers |

A box that fails two checks in a row gets one message in the lab channel. It gets another only
when it recovers, so a long outage is two messages, not one every 10 minutes.

## Silencing

`touch ~/health/quiet-<box>` silences one box until the file is removed. Use it before planned
work on that box.
