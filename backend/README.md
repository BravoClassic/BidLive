# BidLive backend

Follow [Local development](../README.md#local-development) from the repository root for Python setup, optional environment configuration and startup. See [Testing](../README.md#testing) for pytest and Ruff commands.

The [FastAPI application](app/main.py) registers the [liveness endpoint](app/api/health.py). `GET /api/health` returns HTTP 200 and `{"status":"ok"}` without contacting external services.
