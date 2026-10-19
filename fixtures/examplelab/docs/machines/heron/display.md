# heron's display

heron runs headless almost always. When it needs a screen, the rack's console monitor is
plugged into the card's first DisplayPort output.

| Output | Use |
|---|---|
| DisplayPort 1 | the console monitor, 2560x1440 at 60 Hz |
| DisplayPort 2-3 | unused |
| HDMI | a dummy plug, so the desktop session has a display for streaming |

The dummy plug reports 2560x1440, the same as the console monitor, so a streamed desktop opens
at the size the windows were left in.

## The desktop

A minimal desktop session starts at boot and logs in `ops` automatically, only so that the
streaming host has a session to share. It runs nothing else.

## Fonts and scaling

100% scaling. At 2560x1440 that is small on the console monitor and right on finch's screen,
where it is usually viewed.
