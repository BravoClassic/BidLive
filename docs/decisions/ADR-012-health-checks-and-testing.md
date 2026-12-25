# ADR-012: Health Checks and Backend Testing Strategy

- **Status:** Proposed
- **Date:** 2026-12-22
- **Decider:** Gerald Akorli
- **Related issues:** [#1 — Initialize monorepo and development environment](https://github.com/BravoClassic/BidLive/issues/1)

## Context

BidLive requires a lightweight mechanism for determining whether the backend application is responsive. As the platform grows to depend on external services such as PostgreSQL and potentially Redis, it becomes necessary to distinguish application liveness from operational readiness.

The project also requires a repeatable testing strategy that verifies application behavior and maintains consistent code quality throughout development.

## Decision

Implement `GET /api/health` as a lightweight liveness endpoint that returns HTTP 200 with a JSON response of `{"status": "ok"}`.

Keep the liveness endpoint independent of external services. Evaluate dependency readiness separately when those services are introduced.

Use pytest and FastAPI's TestClient for automated endpoint testing, alongside Ruff for static analysis and formatting.

## Alternatives considered

| Option | Advantages | Disadvantages |
|---|---|---|
| Combine liveness and readiness checks | Provides a single endpoint for monitoring | External service failures may incorrectly indicate that the application requires restarting |
| Separate liveness and readiness checks | Distinguishes application responsiveness from dependency availability | Requires additional monitoring configuration |
| Start Uvicorn for every automated test | Verifies actual network communication and server initialization | Introduces additional execution overhead and potential port conflicts |
| Use FastAPI's TestClient | Enables lightweight, in-process application testing | Does not verify actual network connectivity or Uvicorn startup |
| Rely exclusively on static analysis | Identifies common code quality issues | Cannot verify application behavior or API contracts |

## Rationale

### Health endpoint

The health endpoint provides a lightweight mechanism for determining whether the backend application can receive and respond to requests.

Its implementation remains independent of business logic, database queries and external service availability to minimize unnecessary processing and avoid misleading liveness failures.

### Liveness and readiness

Liveness determines whether an application is alive and responsive, while readiness determines whether it can serve its intended traffic.

If PostgreSQL becomes temporarily unavailable, the backend may remain responsive while being unable to process auction transactions.

Separating these concerns allows infrastructure to temporarily remove an application instance from service without unnecessarily restarting a healthy process.

The readiness strategy will be revisited as external dependencies are introduced.

### Automated endpoint testing

FastAPI's TestClient communicates directly with the application's ASGI interface without requiring a running Uvicorn server or an actual network connection.

This reduces testing overhead and allows endpoint behavior to be verified independently of server startup and network configuration.

Live server verification remains necessary to validate Uvicorn initialization and HTTP connectivity.

### API contract verification

The health endpoint test verifies both the HTTP response status code and the JSON response body.

A successful HTTP status code alone does not guarantee that the application returns the expected response data.

Verifying both properties allows the test to detect unintended changes to the endpoint's API contract.

### Static analysis and code quality

Ruff provides linting and formatting capabilities that help identify potential defects and maintain consistent coding standards.

Pytest executes automated tests to verify application behavior against expected outcomes.

Using both tools provides complementary safeguards against code quality issues and behavioral regressions.

## Consequences

- Application responsiveness can be monitored independently of external dependencies.
- Automated endpoint tests can execute without starting a network server.
- API contract regressions can be detected during development.
- Static analysis and formatting checks improve code consistency.
- Passing endpoint tests do not guarantee production readiness.
- Live server and integration testing remain necessary.
- Readiness requirements must be reassessed when external services are introduced.

## References

- [FastAPI — Testing](https://fastapi.tiangolo.com/tutorial/testing/)
- [FastAPI — TestClient](https://fastapi.tiangolo.com/reference/testclient/)
- [pytest — Assertions](https://docs.pytest.org/en/stable/how-to/assert.html)
- [Ruff — Documentation](https://docs.astral.sh/ruff/)
- [Kubernetes — Liveness, Readiness and Startup Probes](https://kubernetes.io/docs/concepts/configuration/liveness-readiness-startup-probes/)