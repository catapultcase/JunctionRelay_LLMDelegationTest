# heron

The always-on GPU server: one 24 GB card running the support models (speech-to-text,
text-to-speech, embeddings) and a dense 27B for quick questions. It sits in the LLM rack under
the accelerator pair.

| | |
|---|---|
| Address | `192.0.2.20` |
| Login | `ops`, keys only |
| OS | Linux, the current LTS release |
| CPU / RAM | 12 cores, 96 GB DDR5 |
| GPU | one 24 GB card, power-capped at 300 W |
| PSU | 1000 W |
| Disk | 2 TB NVMe (OS and the local model copies) |
| Serving | llama-swap on port 8080 |

## What it serves

| Model | Port | Slots |
|---|---|---|
| dense 27B, Q4 | 8080 (through llama-swap) | 2 fixed slots of 128K |
| speech-to-text | 8090 | 1 |
| text-to-speech | 8091 | 1 |
| embeddings | 8092 | 4 |

The dense model stays loaded; llama-swap never unloads it for another model. The details, and
why the slots are fixed, are on [Serving](serving.md).

## Who uses it

- The agent on osprey, for speech in and out of the voice calls.
- OpenCode on finch, as the `heron` provider, for quick questions.
- The bench queue on osprey, when it measures heron.

## Pages

- [Reaching it](reaching-it.md)
- [Serving](serving.md)
- [Rebuild](rebuild.md)
- [Encryption](encryption.md)
- [Display](display.md)
- [Streaming](streaming.md)
- [Peripherals](peripherals.md)
- [Power](power.md)
