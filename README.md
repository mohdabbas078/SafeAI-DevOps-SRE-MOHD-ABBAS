# FastAPI service

Start the service from the repository root with Docker and Docker Compose.

```sh
docker compose up --build -d
```

Docker publishes the service on localhost. Check both routes and confirm that
`docker compose ps` reports the container as healthy.

```sh
curl -fsS http://127.0.0.1:8000/
curl -fsS http://127.0.0.1:8000/health
docker compose ps
docker compose logs api
```

`GET /` returns `{"message":"Hello from FastAPI"}` and `GET /health` returns
`{"status":"ok"}`. Set `HOST_PORT`, `APP_PORT`, or `LOG_LEVEL` in the shell
or a Compose `.env` file to override the defaults of `8000`, `8000`, and
`INFO`. A standalone launch with `python app.py` also accepts `APP_HOST`,
which defaults to `0.0.0.0`.

## Automatic Crash Recovery

The `unless-stopped` policy restarts the container when the application process
exits unexpectedly. A failing health check can mark the container `unhealthy`.
Restart policies act on process exits, so health check failures alone leave
the container running.

Start the service and wait for it to be healthy. Run the following blocks
in the same shell. The final HTTP check uses the default host port of 8000.

```sh
docker compose up --build -d --wait --wait-timeout 60
container_id=$(docker compose ps -q api)
docker inspect --format '{{.State.Health.Status}}' "$container_id"
before=$(docker inspect --format '{{.RestartCount}}' "$container_id")
echo "Initial restart count: $before"
```

Kill the application process to simulate a crash. Compose's init process
runs as PID 1, and the command below uses the image's Python and runs as the
same non-root user as the application. Expect a brief interruption.

```sh
sleep 10
docker compose exec -T api python - <<'PY'
import os
import signal
from pathlib import Path

pids = []
for cmdline in Path("/proc").glob("[0-9]*/cmdline"):
    try:
        if cmdline.read_bytes() == b"python\x00app.py\x00":
            pids.append(int(cmdline.parent.name))
    except (FileNotFoundError, ProcessLookupError, PermissionError):
        continue

if len(pids) != 1:
    raise SystemExit(f"Expected one application process, found {pids}")
os.kill(pids[0], signal.SIGKILL)
PY
```

Wait up to 60 seconds for the same container to report a higher restart
count and become healthy, then check the published endpoint.

```sh
(
  for attempt in $(seq 1 60); do
    after=$(docker inspect --format '{{.RestartCount}}' "$container_id") || exit 1
    health=$(docker inspect --format '{{if .State.Health}}{{.State.Health.Status}}{{end}}' "$container_id") || exit 1
    if [ "$after" -gt "$before" ] && [ "$health" = healthy ]; then
      echo "Restart count: $before -> $after. Container is healthy."
      curl -fsS http://127.0.0.1:8000/health
      exit $?
    fi
    sleep 1
  done
  echo "Timed out waiting for crash recovery." >&2
  exit 1
)
```

## Shutdown

Stop and remove the Compose resources with:

```sh
docker compose down
```

## Tests

Run the tests locally with Python 3.13.

```sh
python3 -m venv .venv
.venv/bin/python -m pip install -r requirements-dev.txt
.venv/bin/python -m pytest
```

## Verification

| Check | Status | Result |
| --- | --- | --- |
| Compose configuration | PASS | `docker compose config -q` succeeded. |
| Container build and startup | PASS | `docker compose up --build -d --wait --wait-timeout 60` built the image using cached layers and started the service. |
| Both HTTP endpoints and container health | PASS | `GET /` and `GET /health` returned HTTP 200 with the expected JSON on `127.0.0.1:18080`, and Docker reported the container as healthy. |
| Automatic crash recovery | PASS | After the app process received `SIGKILL`, the same container's restart count increased from 0 to 1, it returned to healthy, and `/health` returned `{"status":"ok"}`. |
| Pytest | PASS | `.venv/bin/python -m pytest` reported 2 passed and 1 deprecation warning. |
