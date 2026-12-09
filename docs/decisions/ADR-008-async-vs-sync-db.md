# ADR-008: Async or sync database access

- **Status:** Open — Gerald decides in #5
- **Related issues:** #4, #5, #12, #16

## Context

FastAPI runs `async def` endpoints on the event loop and `def` endpoints in a threadpool. WebSocket handlers and the background finalizer are async. A blocking call inside `async def` stalls every connection on that worker.

## Decision

*To be written by Gerald.*

## Alternatives to evaluate

| Option | Consider |
|---|---|
| Async SQLAlchemy + asyncpg (or psycopg async) | One model across HTTP, WS and background tasks; beware lazy loading (`MissingGreenlet`) and sharing sessions across tasks |
| Sync SQLAlchemy + psycopg, `def` endpoints | Simpler mental model, familiar from PharmaPredict; async code must offload DB work to threads |
| Mixed | Flexibility; two patterns to keep straight |

## Rationale / Consequences

*To be written by Gerald.*
