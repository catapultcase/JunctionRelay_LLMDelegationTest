# Deploying osprey's scripts

Masters live in the lab's config repo under `osprey/`. Nothing is edited on osprey itself.

```
cd config-repo/osprey
./deploy.sh
```

`deploy.sh` copies each script to `~/bin` on osprey over SSH (`ops@192.0.2.30`), installs the
crontab from `crontab.txt`, and prints a diff of anything that changed. It refuses to run if
osprey has a local change the repo does not, so a hot fix on the box is never silently lost.

## After deploying

- `crontab -l` on osprey matches `crontab.txt`.
- `health.sh --once` runs clean.
