# Rebuilding heron

1. Install the current LTS Linux from USB, full-disk encryption on (see
   [Encryption](encryption.md)), user `ops`.
2. Network: DHCP. The router's reservation gives `192.0.2.20`; if the board changed, update the
   reservation's MAC first.
3. The NVIDIA driver from the distribution's repository, then reboot. Check: `nvidia-smi` lists
   one 24 GB card.
4. The power cap unit (`gpu-power-cap.service`, 300 W) from the config repo; enable it.
5. llama-server: build from source with CUDA, install to `/opt/llm/bin`.
6. llama-swap: the release binary to `/opt/llm/bin`, the config from the config repo to
   `/opt/llm/llama-swap.yaml`, the unit to `/etc/systemd/system/llama-swap.service`. Enable it.
7. The archive mount: `archive.mount` from the config repo, user `heron`, read-only, from
   harbor's `archive` share. Check: `ls /mnt/archive` lists the model folders.
8. Copy the dense model and the three small models from the archive to `/opt/llm/models`.
9. The firewall: allow 8080-8092 from `192.0.2.0/24`, SSH from osprey, finch and gannet only.
10. Start llama-swap. Check: `curl http://192.0.2.20:8080/v1/models` lists the dense model.

The whole rebuild takes about three hours, most of it copying weights (the 10G link to harbor
moves the dense model in about four minutes; everything else is install time).

## After the rebuild

- Add heron's new SSH host key on osprey, finch and gannet.
- Run the speed suite from osprey against heron to record the new baseline.
