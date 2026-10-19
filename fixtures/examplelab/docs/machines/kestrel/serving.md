# kestrel's serving

llama-swap on port 8080, started by hand from a desktop shortcut that also applies the power cap
and opens the firewall rule. Closing it removes the rule again.

| Setting | Value |
|---|---|
| Model | dense 27B, Q5 |
| Slots | 4 over one shared 192K pool |
| KV cache | 16-bit |
| Draft head | yes (MTP) |
| Power cap | 450 W |

The shared pool suits kestrel: it serves one person at a time, and one long session can take
the whole 192K. Decode is about 100 tokens per second alone and about 70 each with four streams.

## Starting and stopping

The shortcut "Serve" on the desktop starts llama-swap minimized and loads the model; the
shortcut "Stop serving" stops it and resets the power cap. A game launched while serving runs,
but slowly; stop serving first.

## The firewall rule

Port 8080 from `192.0.2.0/24`, added by "Serve" and removed by "Stop serving". Nothing listens
on 8080 when kestrel is not serving.
