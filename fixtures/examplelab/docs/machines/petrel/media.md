# petrel's media

petrel plays from the media server on harbor, `http://192.0.2.10:8096`, with the server's own
client app. It decodes everything in hardware, so harbor never transcodes for it.

| Setting | Value |
|---|---|
| Output | 4K at 60 Hz, HDR passthrough |
| Audio | passthrough to the receiver |
| Remote | the TV remote over HDMI-CEC |

## When playback stutters

Check the living-room switch first: petrel's link should show 1G. A 100M link means the cable
behind the TV has been knocked loose again.
