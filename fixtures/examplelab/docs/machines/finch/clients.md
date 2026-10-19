# finch's clients

| Client | Talks to |
|---|---|
| OpenCode | the pair (`http://192.0.2.40:8888/v1`), heron (`http://192.0.2.20:8080/v1`), kestrel when it serves |
| Browser | the dashboard on harbor, the router's UI, tern's UI |
| Streaming client | heron's desktop (paired once) |
| VPN | the router, UDP 51820, when away from home |

finch has keys to harbor, heron, osprey, plover and gannet. It has no key to the router's
`admin` account; router changes go through the web UI.

## Away from home

The VPN gives finch the LAN as if local, so every address in the docs works unchanged. The
pair's API over the VPN is usable for chat and slow for long prompts.
