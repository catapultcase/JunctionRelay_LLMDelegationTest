# Reaching wren

wren is at `192.0.2.40` on the LAN.

## SSH

```
ssh ops@192.0.2.40
```

Keys only. The keys allowed in are osprey's, finch's and gannet's,
and nothing else; a new client is added by hand to `authorized_keys` and noted here.

## When it does not answer

1. `ping 192.0.2.40` from osprey.
2. No answer: check core switch, ports 7 (head) and 8 (worker), then the power LED.
3. Ping answers but SSH does not: the console, through merlin if nobody is in the room.

The router's lease table (Status, DHCP leases) shows whether wren asked for its address at all.
