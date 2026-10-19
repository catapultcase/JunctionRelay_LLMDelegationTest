# harbor's containers

Every container on harbor, its port and what depends on it. Images track the upstream
`latest` tag unless a pin is written here; nothing is pinned today.

| Container | Port | Image | Appdata | Used by |
|---|---|---|---|---|
| dashboard | 3000 | the dashboard image | `appdata/dashboard` | everyone; first page |
| search | 18080 | the metasearch image | `appdata/search` | the agents, browsers |
| git | 3300 | the forge image | `appdata/git` | mirrors, every repo |
| media | 8096 | the media server image | `appdata/media` | the TVs, petrel |
| mqtt | 1883 | the broker image | `appdata/mqtt` | the house devices, tern |

## The dashboard

`http://192.0.2.10:3000`. A static board of tiles; each tile pings its service every 30 seconds
and turns red after two misses. Its config is one YAML file in `appdata/dashboard`, edited by
hand and kept in git.

## Search

The agents call the JSON endpoint:

| Use | URL |
|---|---|
| Browser | `http://192.0.2.10:18080` |
| Agents | `http://192.0.2.10:18080/search?q=<query>&format=json` |

The JSON format is off by default in the image and has to be enabled in `settings.yml` under
`search.formats`. Without it the agents get an HTTP 403 and report that search is down.

Rate limiting is off: the only clients are on the LAN, and the limiter blocked the agents'
bursts of five or six queries at a time.

## Git

`http://192.0.2.10:3300`. Pull mirrors of every upstream the lab runs, synced every 8 hours,
plus the lab's own repos. SSH for git is on port 2222 so it does not collide with harbor's own
SSH on 22.

## Media

`http://192.0.2.10:8096`. Reads the `media` share read-only. Hardware transcoding is off; the
CPU handles the two streams the house ever plays at once.

## MQTT

Port 1883, no TLS, username and password per device. The router allows the IoT network to reach
`192.0.2.10:1883` and nothing else on harbor.

## Updating

The Docker tab's "check for updates", then "apply update" one container at a time. The
dashboard goes first, because its tiles show whether the others came back.
