# Reaching tern

tern is at `192.0.2.80` on the LAN.

## SSH

```
ssh ops@192.0.2.80
```

Keys only. The keys allowed in are osprey's, finch's and gannet's,
and nothing else; a new client is added by hand to `authorized_keys` and noted here.

## When it does not answer

1. `ping 192.0.2.80` from osprey.
2. No answer: check core switch, port 10, then the power LED.
3. Ping answers but SSH does not: the console, through merlin if nobody is in the room.

The router's lease table (Status, DHCP leases) shows whether tern asked for its address at all.
