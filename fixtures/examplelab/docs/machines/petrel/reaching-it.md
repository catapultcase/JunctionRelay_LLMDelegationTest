# Reaching petrel

petrel is at `192.0.2.95` on the LAN.

## SSH

```
ssh lab@192.0.2.95
```

Keys only. The keys allowed in are osprey's, finch's and gannet's,
and nothing else; a new client is added by hand to `authorized_keys` and noted here.

## When it does not answer

1. `ping 192.0.2.95` from osprey.
2. No answer: check the living-room switch, which uplinks to the core switch, port 14, then the power LED.
3. Ping answers but SSH does not: the console, through merlin if nobody is in the room.

The router's lease table (Status, DHCP leases) shows whether petrel asked for its address at all.
