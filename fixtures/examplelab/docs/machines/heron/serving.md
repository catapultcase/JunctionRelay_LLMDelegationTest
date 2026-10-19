# heron's serving

llama-swap on port 8080 in front of llama-server, plus three small services on their own
ports. Config: `/opt/llm/llama-swap.yaml`, master copy in the lab's config repo.

## The dense model

The dense 27B at Q4, **served as 2 fixed slots of 128K** each, with the KV cache at 8 bits.
"Fixed" means each slot has its own 128K; a long request in one slot never takes context from
the other. The alternative, one shared pool, let a single long session starve the second user.

| Setting | Value |
|---|---|
| Model | dense 27B, Q4 |
| Slots | 2 |
| Context per slot | 128K |
| KV cache | 8-bit |
| Draft model | none |
| Loaded | always (`ttl: 0`) |

It decodes at about 38 tokens per second with one stream and about 30 each with two.

## The small services

| Service | Port | Model size | VRAM |
|---|---|---|---|
| speech-to-text | 8090 | 0.6B | 2 GB |
| text-to-speech | 8091 | 82M | 1 GB |
| embeddings | 8092 | 0.6B | 1.5 GB |

With the dense model loaded, the card has about 1.5 GB free.

## Power cap

The card is capped at 300 W by a systemd unit that runs `nvidia-smi -pl 300` at boot. Decode
speed at 300 W is within 3% of the uncapped speed; prefill loses about 8%.

## A stuck card

Every request times out and `nvidia-smi` hangs. Restart llama-swap first; if `nvidia-smi` still
hangs, reboot heron. This happened twice in a year, both times after a driver update.

## Updating llama-server

The build tracks upstream's latest release. Build on heron, restart llama-swap, then run the
speed suite against heron from osprey to check nothing regressed.
