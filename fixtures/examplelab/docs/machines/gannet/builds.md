# What gannet builds

| Build | Output | Goes to |
|---|---|---|
| llama-server with CUDA | `/srv/builds/llama/<version>/` | heron, by `install-llama.sh` |
| the lab's container images | the registry on harbor's git (port 3300) | harbor's Docker tab |
| the dashboard's static files | `/srv/builds/dashboard/` | harbor, appdata |

## The registry

Images push to the registry built into harbor's git forge at `192.0.2.10:3300`. harbor pulls
from there; nothing pulls lab images from the internet.

## Caches

Build caches on the 4 TB HDD at `/srv/cache`. They can be deleted at any time; the next build
is slower, nothing breaks.
