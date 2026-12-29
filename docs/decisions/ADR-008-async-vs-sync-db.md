# ADR-008: Async or sync database access

- **Status:** Proposed — Gerald decides in #5
- **Related issues:** [#2](https://github.com/BravoClassic/BidLive/issues/2), #4, #5, #12, #16

## Context

FastAPI runs `async def` endpoints on the event loop and `def` endpoints in a threadpool. WebSocket handlers and the background finalizer are async. A blocking call inside `async def` stalls every connection on that worker.

## Decisions

I will be using Async SQLAlchemy + asyncpg because it fits naturally with WebSocket integration and that's a key part of BidLive.

## Alternatives

| Option | Consider |
|---|---|
| Async SQLAlchemy + asyncpg (or psycopg async) | One model across HTTP, WS and background tasks; beware lazy loading (`MissingGreenlet`) and sharing sessions across tasks |
| Sync SQLAlchemy + psycopg, `def` endpoints | Simpler mental model, familiar from PharmaPredict; async code must offload DB work to threads |
| Mixed | Flexibility; two patterns to keep straight |

I rejected the Sync SQLAlchemy + psycopg and mixed methods because the former approach requires offloading blocking database operations when called from asynchronous contexts and the latter introduces unnecessary implementation complexity.

## Rationale / Consequences

With async SQLAlchemy + asyncpg we have WebSocket and background task compatibility. We have non-blocking database I/O. I am accepting the risk of accidental blocking, debugging complexity, greater implementation discipline and each concurrent database task requires its own AsyncSession. I will prevent accidental blocking by not calling blocking operations within asynchronous functions.
