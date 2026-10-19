# heron's disk encryption

The NVMe is LUKS2 with the root filesystem inside. Unlocking happens at boot from the TPM,
bound to PCR 7 (Secure Boot state), so heron reboots unattended.

## When the TPM refuses

A firmware update or a Secure Boot change moves PCR 7, and the TPM no longer releases the key.
heron then stops at the passphrase prompt on its console. Type the recovery passphrase (in the
password manager under "heron LUKS"), boot, and re-enroll:

```
sudo systemd-cryptenroll --wipe-slot=tpm2 --tpm2-device=auto --tpm2-pcrs=7 /dev/nvme0n1p3
```

## What is not encrypted

The EFI partition (512 MB) and nothing else. The models are on the encrypted root, so a stolen
disk carries no weights in the clear, which matters only for the few fine-tunes the lab made
itself.

## Key slots

| Slot | What |
|---|---|
| 0 | the recovery passphrase |
| 1 | the TPM |

Two slots, no more. A key file on a USB stick was tried and removed: it was always plugged in.
