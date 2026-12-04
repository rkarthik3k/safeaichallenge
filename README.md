# Run it like it matters

A tiny Python HTTP service, packaged so a stranger can run it with one command.

## Start
Needs Docker plus Compose (v2 plugin or standalone `docker-compose`; the Makefile detects which) and `python3` on the host. No `curl` needed.
Your user must be allowed to use Docker (`sudo usermod -aG docker $USER`, then log out and in), or prefix commands with `sudo`.

    make up        # builds, starts, and waits until /healthz answers

## Is it healthy?
    make health                              # {"status": "ok"}
    docker compose ps                        # STATUS shows "healthy" (or docker-compose ps)
    python3 scripts/get.py '/greet?name=Ada' # {"message": "hello, Ada"}  (curl works too)

## It comes back by itself
`restart: unless-stopped` restarts the container whenever the process exits.

    make crash     # hits /crash (demo-only), waits, shows it running and healthy again

## Tests
    make test      # stdlib only, no Docker needed

## Stop
    make down

## Layout
- `app/server.py` – the service (`/healthz`, `/greet?name=`, demo-only `/crash`)
- `tests/` – unit tests
- `Dockerfile`, `docker-compose.yml`, `Makefile`

## Design notes
- Standard library only: no dependencies to pin or patch.
- Runs as a non-root user. Handles SIGTERM by finishing in-flight requests, then exiting, so `docker compose stop` doesn't cut requests off.
- `/crash` only exists when `ENABLE_CRASH=1`. Compose sets that for the demo; it is off by default.

## Known limits (honest)
- Plain Compose restarts on process *exit*, not on a failing health check. A hung-but-alive process would be marked `unhealthy` but not restarted. In Kubernetes a liveness probe does this; in Compose you'd add something like `willfarrell/autoheal`.
- A single replica, so `make up` on an existing stack recreates the container with a brief gap. Zero-drop updates need two replicas behind a proxy (not done).

## What I'd change
Add a second replica behind a small proxy (e.g. nginx) so a rolling update drops nothing, and test it by running a request loop during `docker compose up --build`.

## If I were on call
Alert on: health-check failures for >1 minute, or restart count climbing (crash loop). Both mean users are failing right now and the self-healing isn't fixing it.

## What I checked
- `make test`: 4 unit tests pass (no Docker needed).
- `make up`: builds and reports `healthy`.
- `make crash`: `/crash` killed the process; Docker restarted it within seconds
  and `/healthz` returned `{"status": "ok"}` again.
- `docker compose stop`: logs end with `shut down cleanly` and the stop took ~1s,
  so SIGTERM is handled and in-flight requests finish.

## A bug I hit
My first image ran as a non-root user but couldn't read the copied `server.py`
(the host file wasn't world-readable), so the container crash-looped with
"Permission denied". The restart policy kept restarting it, which hide the problem
until I read the logs. The Dockerfile now sets the file's permissions explicitly.
That's also why restart count is the first thing I'd alert on.

## Not done
No zero-downtime rolling update, Kubernetes, or Terraform.

## Stretches optional
One thing you'd alert on and why, or a short runbook

A short runbook section: "restart count rising, check docker compose logs web, look for permission or startup errors." This is an example I have for now
