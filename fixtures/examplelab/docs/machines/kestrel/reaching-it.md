# Reaching kestrel

kestrel is at `192.0.2.21` on the LAN.

## SSH

```
ssh lab@192.0.2.21
```

Keys only (the Windows OpenSSH server, started at boot). The keys allowed in are osprey's, finch's and gannet's,
and nothing else; a new client is added by hand to `authorized_keys` and noted here.

## When it does not answer

1. `ping 192.0.2.21` from osprey.
2. No answer: check core switch, port 9, then the power LED.
3. Ping answers but SSH does not: the console, through merlin if nobody is in the room.

The router's lease table (Status, DHCP leases) shows whether kestrel asked for its address at all.
