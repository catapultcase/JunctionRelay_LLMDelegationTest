# tern's automation

The UI and API are at `http://192.0.2.80:8123`. Devices on the IoT network reach tern on 8123
and the MQTT broker on harbor (`192.0.2.10:1883`); they reach nothing else.

| Integration | What |
|---|---|
| Zigbee | 42 devices through the USB stick |
| MQTT | the sensors that speak it, through harbor's broker |
| Voice | three satellites; speech goes to heron (ports 8090 and 8091) |

## Voice

The satellites listen for the wake word locally. After it, speech goes to heron's speech-to-text
on port 8090, the answer comes from tern's own intents or, for anything else, from the agent on
osprey, and the reply is spoken by heron's text-to-speech on port 8091.

## Backups

tern makes its own backup every night at 02:30 to its local disk; the newest three are kept. These
are copied to harbor's `backups` share weekly by hand.
