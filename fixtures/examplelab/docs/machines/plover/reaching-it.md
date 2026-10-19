# Reaching plover

plover is at `192.0.2.60` on the LAN.

## SSH

```
ssh backup_admin@192.0.2.60
```

Keys only. The keys allowed in are osprey's, finch's and gannet's,
and nothing else; a new client is added by hand to `authorized_keys` and noted here.

## When it does not answer

1. `ping 192.0.2.60` from osprey.
2. No answer: check core switch, port 5, then the power LED.
3. Ping answers but SSH does not: the console, through merlin if nobody is in the room.

The router's lease table (Status, DHCP leases) shows whether plover asked for its address at all.
