# NAS Workspace

Repository holding the configuration of all my Docker Compose stacks, deployed with [Komodo](https://komo.do/), updated with [Renovate](https://docs.renovatebot.com/).

## How it works

Renovate will automatically look for new Docker image versions and open a PR. Once approved and merged, it will trigger Komodo, and replace the Docker image of said app to its newer version.

## Stacks

Generated from `docker-compose/*/compose.yaml` by `scripts/generate_readme_tables.py`; do not edit by hand. A GitHub Action refreshes it on pull requests, or run `uv run scripts/generate_readme_tables.py` locally.

<!-- stacks:start -->
| Stack | Image(s) | Host ports | Variables to set in Komodo |
| --- | --- | --- | --- |
| `audiobookshelf` | `ghcr.io/advplyr/audiobookshelf` | 13378 | - |
| `bazarr` | `ghcr.io/linuxserver/bazarr` | 6767 | - |
| `beszel` | `henrygd/beszel`<br>`henrygd/beszel-agent` | 8090, host | `KEY` |
| `changedetection` | `ghcr.io/dgtlmoon/changedetection.io` | 5050 | - |
| `cross-seed` | `ghcr.io/cross-seed/cross-seed` | 2468 | - |
| `cyberchef` | `ghcr.io/gchq/cyberchef` | 4564 | - |
| `ddns-updater` | `qmcgaw/ddns-updater` | 8008 | `SHOUTRRR_ADDRESSES` |
| `fail2ban` | `lscr.io/linuxserver/fail2ban` | host | - |
| `filebrowser-quantum` | `gtstef/filebrowser` | 8147 | - |
| `flaresolverr` | `ghcr.io/flaresolverr/flaresolverr` | 8191 | - |
| `glance` | `glanceapp/glance` | 6699 | - |
| `gluetun` | `qmcgaw/gluetun`<br>`lscr.io/linuxserver/qbittorrent`<br>`slskd/slskd` | 5030, 5031, 6881, 8080, 50300 | `OPENVPN_PASSWORD`, `OPENVPN_USER`, `SLSKD_VPN_GLUETUN_API_KEY`, `SLSKD_VPN_GLUETUN_URL` |
| `homepage` | `ghcr.io/gethomepage/homepage`<br>`wollomatic/socket-proxy` | 3000 | `HOMEPAGE_AUTH_PASSWORD`, `HOMEPAGE_AUTH_SECRET` |
| `jellyfin` | `lscr.io/linuxserver/jellyfin` | 8096 | - |
| `joplin` | `postgres`<br>`joplin/server` | 22300 | `MAILER_AUTH_PASSWORD`, `MAILER_AUTH_USER`, `MAILER_NOREPLY_EMAIL`, `POSTGRES_DATABASE`, `POSTGRES_DB`, `POSTGRES_PASSWORD`, `POSTGRES_USER` |
| `komga` | `gotson/komga` | 25600 | - |
| `lidarr` | `ghcr.io/linuxserver/lidarr` | 8686 | - |
| `lubelog` | `ghcr.io/hargata/lubelogger` | 1996 | - |
| `metube` | `ghcr.io/alexta69/metube` | 8081 | - |
| `nametag` | `postgres`<br>`ghcr.io/mattogodoy/nametag`<br>`alpine` | 3001 | `CRON_SECRET`, `DB_NAME`, `DB_PASSWORD`, `DB_USER`, `.env` file |
| `navidrome` | `deluan/navidrome` | 4533 | - |
| `netalertx` | `ghcr.io/jokob-sk/netalertx` | host | - |
| `nginx-proxy-manager` | `jc21/nginx-proxy-manager` | 81, 8341, 8766 | - |
| `prowlarr` | `lscr.io/linuxserver/prowlarr` | 9797 | - |
| `radarr` | `ghcr.io/linuxserver/radarr` | 7878 | - |
| `seerr` | `ghcr.io/seerr-team/seerr` | 5055 | - |
| `sonarr` | `ghcr.io/linuxserver/sonarr` | 8989 | - |
| `stirling-pdf` | `frooodle/s-pdf` | 1646 | - |
| `trek` | `mauriceboe/trek` | 3002 | `ENCRYPTION_KEY` |
<!-- stacks:end -->

## fail2ban

Bans an IP after repeated failed logins, based on the Nginx Proxy Manager logs. The covered sites are listed in `docker-compose/fail2ban/config/filter.d/npm-login.conf`.

Bans are IPv4 only: the covered hosts have no IPv6 (AAAA) DNS record. Adding one requires checking that bans work over IPv6.

After editing a file in `docker-compose/fail2ban/config`, restart the stack in Komodo.

```bash
# status and banned IPs
sudo docker exec fail2ban fail2ban-client status npm-login

# unban an IP
sudo docker exec fail2ban fail2ban-client set npm-login unbanip <IP>
```

## Upgrading Komodo

Komodo runs from `/volume2/dockerssd/komodo` on the NAS, outside of this repository. Run these commands from that folder.

1. Find the [latest Komodo release](https://github.com/moghtech/komodo/releases) and read its release notes, especially the breaking changes.
2. Back up the database, and check that a new folder appears in `backups`:

   ```bash
   sudo docker exec komodo-core-1 km database backup -y
   ```

3. Make sure you have a copy of `keys/encryption.key` outside of the NAS. Komodo can't read its secrets without it, and the database backups don't include it.
4. Set the new version in `COMPOSE_KOMODO_IMAGE_TAG` in the `.env` file.
5. Upgrade Komodo:

   ```bash
   sudo docker compose -p komodo -f docker-compose.yml --env-file .env up -d
   ```

6. Check that the server is connected in Komodo, and that `sudo docker logs --tail 40 komodo-core-1` shows no new errors.

Going back to an older version can require restoring the database backup, so check the release notes before changing the version back. See also the [official setup documentation](https://komo.do/docs/setup/ferretdb).

## Resources

* https://docs.renovatebot.com/configuration-options/
* https://nickcunningh.am/blog/how-to-automate-version-updates-for-your-self-hosted-docker-containers-with-gitea-renovate-and-komodo
