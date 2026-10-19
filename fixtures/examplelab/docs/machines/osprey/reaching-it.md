# Reaching osprey

osprey is at `192.0.2.30` on the LAN.

## SSH

```
ssh ops@192.0.2.30
```

Keys only. The keys allowed in are osprey's, finch's and gannet's,
and nothing else; a new client is added by hand to `authorized_keys` and noted here.

## When it does not answer

1. `ping 192.0.2.30` from osprey.
2. No answer: check core switch, port 4, then the power LED.
3. Ping answers but SSH does not: the console, through merlin if nobody is in the room.

The router's lease table (Status, DHCP leases) shows whether osprey asked for its address at all.
