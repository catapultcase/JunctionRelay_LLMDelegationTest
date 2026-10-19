# Reaching finch

finch is at `192.0.2.50` on the LAN.

## SSH

```
ssh lab@192.0.2.50
```

Keys only. The keys allowed in are osprey's, finch's and gannet's,
and nothing else; a new client is added by hand to `authorized_keys` and noted here.

## When it does not answer

1. `ping 192.0.2.50` from osprey.
2. No answer: check Wi-Fi at home; the dock's 2.5G cable on the desk (core switch, port 12), then the power LED.
3. Ping answers but SSH does not: the console, through merlin if nobody is in the room.

The router's lease table (Status, DHCP leases) shows whether finch asked for its address at all.
