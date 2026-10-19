# OpenCode

The coding client, on finch. It talks only to the lab's own models; the escalation door on
osprey is the way to a cloud model, and OpenCode does not use it directly.

## Providers

| Provider | Base URL | Model |
|---|---|---|
| `pair` | `http://192.0.2.40:8888/v1` | the 120B mixture-of-experts model |
| `heron` | `http://192.0.2.20:8080/v1` | the dense 27B |
| `kestrel` | `http://192.0.2.21:8080/v1` | the dense 27B, Q5, when kestrel serves |

The default model is the pair's. heron is the fast choice for short questions; kestrel is the
fast choice for long sessions when it is on.

## Subagents

| Agent | Runs on | For |
|---|---|---|
| `heron-worker` | heron | reading and reporting on a set of files |
| `pair-worker` | the pair, a second stream | the same, when heron is busy |

A worker reads and reports; it never edits. The coordinator merges what the workers report.

## Settings

- Reasoning effort: high for the pair, medium for heron.
- No output cap is set; the models stop on their own.
- The status line shows the model, the context used and the speed of the last answer.

## Updating

OpenCode tracks its latest release; the config lives in the lab's config repo and is copied to
`~/.config/opencode/` by the client setup script.
