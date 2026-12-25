# ADR-010: Backend Application Structure and Routing

- **Status:** Proposed
- **Date:** 2026-12-22
- **Decider:** Gerald Akorli
- **Related issues:** [#1 — Initialize monorepo and development environment](https://github.com/BravoClassic/BidLive/issues/1)

## Context

The initial backend setup contained both the existing `backend/app/` directory and a generated `backend/src/backend/` package. Maintaining both structures introduced unnecessary redundancy and ambiguity regarding the location of application code.

BidLive requires a maintainable backend structure that supports additional endpoints, separates application responsibilities and allows independent testing as the platform grows.

## Decision

Maintain `backend/app/` as the primary application package and remove the redundant generated `backend/src/backend/` package.

Use `app/main.py` as the application entry point, organize related endpoints into separate modules using FastAPI's `APIRouter`, and maintain automated tests in a dedicated `backend/tests/` directory.

## Alternatives considered

| Option | Advantages | Disadvantages |
|---|---|---|
| Retain both application structures | Preserves generated scaffolding | Introduces redundancy and potential import ambiguity |
| Adopt a `src/` layout exclusively | Provides stronger separation between source code and repository root | Requires restructuring the existing application and packaging configuration |
| Define every endpoint in `main.py` | Simple initial implementation | Becomes harder to navigate and maintain as endpoints increase |
| Keep tests inside the application package | Places tests alongside implementation | Mixes testing and application responsibilities |

## Rationale

### Application structure

Maintaining a single application package establishes a consistent location for backend implementation. It simplifies module imports and removes ambiguity about where future functionality should reside.

### Application entry point

The `main.py` module creates the FastAPI application instance and registers API routers. Centralizing application initialization provides a predictable starting point while allowing feature-specific endpoint implementations to remain independent.

### Modular routing

FastAPI's `APIRouter` allows related endpoints to be organized into separate modules with shared configuration and route prefixes. This improves readability, separation of concerns and maintainability as additional features such as authentication, auctions and bidding are introduced.

### Testing architecture

Maintaining tests outside the application package separates automated verification from application implementation. Configuring pytest's Python search path through `pyproject.toml` allows test modules to import the application package consistently without hardcoded machine-specific paths.

## Consequences

- New functionality can be organized into dedicated modules.
- Application initialization and endpoint definitions remain separate.
- Tests can exercise the existing FastAPI application and its registered routes.
- Additional routers require explicit registration.
- The project must maintain consistent import paths and testing configuration.
- An alternative packaging structure may be reconsidered if distribution requirements change.

## References

- [FastAPI — Bigger Applications](https://fastapi.tiangolo.com/tutorial/bigger-applications/)
- [FastAPI — Application Entry Point](https://fastapi.tiangolo.com/fastapi-cli/)
- [pytest — Import Mechanisms](https://docs.pytest.org/en/stable/explanation/pythonpath.html)
- [pytest — Good Integration Practices](https://docs.pytest.org/en/stable/explanation/goodpractices.html)
- [Python — Modules and Packages](https://docs.python.org/3/tutorial/modules.html)