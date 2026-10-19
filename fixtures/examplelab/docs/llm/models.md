# Models

What each box serves today.

| Box | Model | Window | Speed (one stream) |
|---|---|---|---|
| the pair | the 120B mixture-of-experts model, 4-bit | 256K | about 55 tokens/s |
| heron | dense 27B, Q4 | 2 slots of 128K | about 38 tokens/s |
| kestrel | dense 27B, Q5, opt-in | 192K shared over 4 slots | about 100 tokens/s |
| heron | speech-to-text, text-to-speech, embeddings | - | - |

## Choosing a model for a job

- Long reading, many files: the pair (the biggest window).
- A quick answer: heron.
- A long coding session when kestrel is on: kestrel.

## The archive

Every model's weights are in harbor's `archive` share, one folder per model, each with its
source repo in `.hf-repo`. New weights come in through osprey's download queue only.
