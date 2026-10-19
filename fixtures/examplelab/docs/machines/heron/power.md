# heron's power

| State | Draw at the wall |
|---|---|
| Idle, dense model loaded | about 85 W |
| Decoding, one stream | about 310 W |
| Prefill, long prompt | about 390 W |

The card's 300 W cap is the largest part of that; the rest is the CPU, RAM and fans.

## The UPS

heron is on the rack UPS and is a NUT client of harbor. It shuts down when harbor's NUT server
reports 40% battery left, ahead of harbor itself.

## Coming back after an outage

The BIOS powers heron on when AC returns. The disk unlocks from the TPM, llama-swap starts and
loads the dense model; heron answers on port 8080 about three minutes after power returns. The
archive mount waits for harbor, which takes longer; heron does not need it to serve, because the
models are copied locally.
