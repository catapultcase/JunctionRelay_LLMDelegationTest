# The agent on osprey

The lab's assistant runs on osprey as a user service under `ops`. It answers in the lab
channel and in voice calls, and it uses the local models only, with the escalation door as the
one exception (see [Escalation](../../scripts/osprey/escalation.md)).

| What | Where |
|---|---|
| Main model | the accelerator pair, `http://192.0.2.40:8888/v1` |
| Fallback model | heron's dense 27B, `http://192.0.2.20:8080/v1` |
| Speech | heron, ports 8090 (in) and 8091 (out) |
| Search | harbor, `http://192.0.2.10:18080` |
| Memory | `~/agent/memory/` |

## Fallback

When the pair does not answer within 20 seconds, the agent switches to heron for the rest of
the conversation and says so in its first reply. It goes back to the pair at the next
conversation.

## Time budget

Each question has a five-minute budget across every tool it calls. When the budget runs out,
the agent answers with what it has and says what it did not finish.
