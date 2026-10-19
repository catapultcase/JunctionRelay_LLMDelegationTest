# The pair

The head and the worker run one engine across both boxes with tensor parallelism of 2. The
model's API is on the head only: `http://192.0.2.40:8888/v1`. The worker has no API.

## The link

A direct cable between the two boxes, with its own addresses outside the LAN: `172.16.10.1` on
the head and `172.16.10.2` on the worker. The engine's cluster traffic stays on the cable; a
host firewall on both boxes blocks the cluster ports on the LAN side.

| Setting | Value |
|---|---|
| Model | the 120B mixture-of-experts model, 4-bit |
| Window | 256K |
| Streams | 4 |
| KV cache | 8-bit |
| Port | 8888 on the head |

Decode is about 55 tokens per second with one stream and about 18 each with four.

## Starting the pair

The worker first, then the head; the head waits up to five minutes for the worker to join.
Both are systemd units, `pair-worker.service` and `pair-head.service`, enabled at boot.

## Symmetry

Whatever is changed on one box is changed on the other: driver, image, kernel, firewall. A pair
that differs is a pair that fails at the next restart.
