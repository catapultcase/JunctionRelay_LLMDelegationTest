# Escalation

`escalation.sh` is the one door from the lab's local models to a cloud model. The agent on
osprey calls it when a question is beyond the local models; nothing else may call a cloud API.

## The kill switch

A physical switch on osprey's front panel, read through a GPIO pin. Off (the default) means the
script refuses every request and says so. On means requests go through, within the limits below.

## Limits

- Max three escalations an hour; a fourth inside the hour is refused with the time the next
  one is allowed.
- Each escalation is one question and one answer; no tool use, no files.
- The question is logged (question only, not the answer) to `/var/log/escalation.log` with the
  time and the caller.

## Cleaning

Before a question leaves, the script strips the lab's addresses (anything in `192.0.2.0/24`),
hostnames from the lab's DNS, and anything that looks like a key or token. A question that is
mostly lab detail after cleaning is refused.

## The key

The cloud API key lives in `/etc/escalation/key`, mode 600, owned by root. The script runs
through a sudo rule that allows exactly this one command.
