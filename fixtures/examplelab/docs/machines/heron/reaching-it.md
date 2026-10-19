# Reaching heron

## SSH

```
# 192.0.2.20
ssh ops@192.0.2.20
```

Keys only. osprey, finch and gannet hold keys. `ops` has passwordless sudo for `systemctl` and
`nvidia-smi` and nothing else; anything more needs the password, which is in the password
manager.

## The API

| What | URL |
|---|---|
| llama-swap (OpenAI-compatible) | `http://192.0.2.20:8080/v1` |
| llama-swap's own UI | `http://192.0.2.20:8080/ui` |
| speech-to-text | `http://192.0.2.20:8090` |
| text-to-speech | `http://192.0.2.20:8091` |
| embeddings | `http://192.0.2.20:8092` |

The firewall on heron allows ports 8080-8092 from the LAN only, and SSH from osprey, finch and
gannet only.

## Remote desktop

Streaming is on [Streaming](streaming.md): heron's desktop can be opened from finch for the
rare job that needs a screen.

## When it does not answer

1. `ping 192.0.2.20` from osprey. No answer: check the switch port (core switch, port 6) and
   the power LED.
2. Ping answers but the API does not: `ssh ops@192.0.2.20 systemctl status llama-swap`.
3. llama-swap is running but every request times out: the card is probably stuck; see
   [Serving](serving.md), "a stuck card".
