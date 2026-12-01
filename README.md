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

Docker restarts the container after a process crash. The health check reports
an unresponsive process as unhealthy. Restart policy triggers on process exit.

Stop and remove the Compose resources with:

```sh
docker compose down
```

Run the tests locally with Python 3.13:

```sh
python3 -m venv .venv
.venv/bin/python -m pip install -r requirements-dev.txt
.venv/bin/python -m pytest
```
