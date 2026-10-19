# egret's display

The bar display shows one page: the status board served by osprey at
`http://192.0.2.30:8300/board`. The page is a fixed 1280x400 canvas; nothing scales.

| Setting | Value |
|---|---|
| Resolution | 1280x400 |
| Browser | kiosk mode, started at boot |
| Refresh | none; the page updates itself over a websocket |

The browser never reloads the page on its own. After a change to the board, reload it from
osprey with `board-reload.sh`, which tells the page to reload itself.

## Screen off at night

The display turns off at 23:00 and on at 07:00 through the HDMI-CEC standby command, from a
cron job on egret.
