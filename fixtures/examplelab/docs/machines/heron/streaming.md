# Streaming heron's desktop

The streaming host runs on heron; the client is on finch.

| | |
|---|---|
| Host | the streaming host, as a user service under `ops` |
| Port | 47990 (web UI), 47984-47990 TCP and 47998-48000 UDP (streams) |
| Client | finch, pairing done once |
| Resolution | 2560x1440 at 60 Hz, from the dummy plug |

## Starting a session

From finch, open the client and pick heron. The session opens on the desktop that is already
logged in. Encoding is on the GPU's encoder, which does not take slots or VRAM from the
dense model in a way that matters (about 200 MB).

## When not to stream

During a benchmark. The encoder shares the card, and a bench run with a stream open reads a
few percent slow. The bench queue on osprey checks for an active stream and waits.

## Pairing again

After a rebuild the pairing is gone. Open `https://192.0.2.20:47990` from finch, sign in, and
enter the PIN the client shows.
