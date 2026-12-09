# BidLive — Architecture (proposed)

> **Status: proposed.** This is the technical lead's starting design. It becomes the accepted architecture once Gerald explains it back and the open questions in issue #2 are resolved. Sections marked *Gerald* are deliverables of specific issues; they're left for you to write, not pre-filled.

## 1. Shape of the system

A **modular monolith**: one FastAPI codebase with clear internal modules, one PostgreSQL database, and a Next.js client. It runs as a single instance for the MVP and as several identical instances in P1.

### 1.1 MVP — single instance (P0)

```mermaid
flowchart LR
  subgraph Client["Browser (Next.js, TypeScript)"]
    UI[Pages and components]
    APIC[HTTP API client]
    WSC[WebSocket client<br/>+ room state reducer]
  end
  subgraph Server["FastAPI process"]
    R[HTTP routers]
    WSR[WebSocket endpoint]
    AUTH[Auth service]
    AUC[Auction service]
    BID[Bidding service]
    FIN[Finalization task<br/>background loop]
    CM[Connection manager<br/>in-memory rooms]
    DB[DB session layer]
  end
  PG[(PostgreSQL<br/>source of truth)]

  UI --> APIC --> R
  UI --> WSC <--> WSR
  R --> AUTH & AUC & BID
  WSR --> AUTH
  WSR --> CM
  AUC & BID & FIN --> DB --> PG
  BID -- "after commit" --> CM
  AUC -- "after commit" --> CM
  FIN -- "after commit" --> CM
```

### 1.2 Extended — multiple instances (P1)

Only the event path changes: instead of calling the local connection manager directly, services publish committed events to a broker, and every instance's subscriber feeds its own local rooms.

```mermaid
flowchart LR
  B1[Buyer A] <-- WS --> I1
  B2[Buyer B] <-- WS --> I2
  subgraph I1["Instance 1"]
    S1[Services] --> P1[Publisher]
    SUB1[Subscriber] --> CM1[Local rooms]
  end
  subgraph I2["Instance 2"]
    S2[Services] --> P2[Publisher]
    SUB2[Subscriber] --> CM2[Local rooms]
  end
  S1 & S2 -- "row-locked transactions" --> PG[(PostgreSQL)]
  P1 & P2 -- "PUBLISH after commit" --> RD[(Redis Pub/Sub)]
  RD -- "SUBSCRIBE" --> SUB1 & SUB2
```

Design the MVP so this swap is small: route all broadcasting through **one function or interface** (for example "publish this committed event"), and keep the connection manager as the only thing that knows about sockets.

## 2. Component responsibilities

| Module (proposed path) | Owns | Must not |
|---|---|---|
| `app/core/` | Settings from environment, security helpers (hashing, tokens), error types | Know about HTTP routes |
| `app/db/` | Engine, session factory, base model, session dependency | Contain business rules |
| `app/models/` | SQLAlchemy ORM classes (schema shape and constraints) | Contain request/response logic |
| `app/schemas/` | Pydantic request/response models: the API contract | Touch the database |
| `app/services/` | Business logic and **transaction boundaries**: auth, auctions, bidding, finalization | Import FastAPI request objects |
| `app/api/` | HTTP routers: parse, authenticate, call a service, map results and errors to HTTP | Implement business rules |
| `app/websocket/` | Connection manager, rooms, event envelope, socket endpoint | Decide bid validity |
| `app/main.py` | App factory, router registration, middleware, startup and shutdown | Business logic |

**Rule of thumb:** routers are thin, services are where decisions happen, and models describe data. If you can't unit-test a rule without starting an HTTP server, it lives in the wrong layer.

### Concepts you'll use

- **Separation of concerns.** Each layer changes for one reason. A UI change shouldn't touch the bidding service, and a new constraint shouldn't touch routers.
- **Dependency injection.** FastAPI `Depends(...)` provides the session, the current user and settings. Tests override these dependencies to inject a test database or a fake user.
- **Session management.** Use one session per request or per unit of work, never shared across concurrent tasks. Each background loop iteration and each WebSocket message gets its own session.
- **Repository pattern.** It's an extra layer that hides SQLAlchemy behind methods. It's useful when queries are reused widely or storage might change; **unnecessary here at first**, since services can use the session directly.
- **Transaction boundaries.** A service method that changes auction state should own exactly one short transaction. Nothing slow (network calls, broadcasting) happens while a lock is held.
- **Async vs sync.** WebSockets and the background finalizer are naturally async. Blocking calls (sync DB drivers, heavy CPU work such as password hashing) inside `async def` stall every connection on that worker. Decide in #5 (ADR-008).
- **Configuration.** Read everything from environment variables through one typed settings object. Defaults are safe for local development only, and real secrets never live in the repo.
- **Startup and shutdown.** FastAPI's `lifespan` handler starts the finalizer loop (and later the Redis subscriber) and stops them cleanly, closing sockets and the DB engine.
- **Error handling.** Map expected domain errors (not found, forbidden, invalid transition, bid rejected) to stable HTTP status codes and a consistent error body. Unexpected errors are logged with detail and returned as a generic 500, never a stack trace.

## 3. Data model

*Gerald — issue #3.* Produce the conceptual ER diagram, logical schema and constraint plan in `DATABASE_DESIGN.md`, then copy the final Mermaid ER diagram here.

## 4. Auction lifecycle

```mermaid
stateDiagram-v2
  [*] --> DRAFT: seller creates
  DRAFT --> LIVE: seller starts (sets start and end time)
  DRAFT --> CANCELLED: seller cancels
  LIVE --> ENDED: system finalizes after deadline
  ENDED --> [*]
  CANCELLED --> [*]
```

Questions to settle in #10: who may trigger each transition? Should a `LIVE` auction be cancellable? (The spec allows only `DRAFT → CANCELLED`.) What exactly happens to the version counter on each transition?

## 5. Accepting a bid (conceptual)

This is the required order of operations from the spec. How you implement each step is your design in #11–#13.

```mermaid
sequenceDiagram
  autonumber
  participant C as Buyer
  participant API as POST /api/auctions/{id}/bids
  participant S as Bidding service
  participant PG as PostgreSQL
  participant CM as Connection manager
  participant O as Everyone in the room

  C->>API: amount (cents) + idempotency key, with credentials
  API->>API: authenticate; identity comes from the token, not the body
  API->>S: place bid(auction, user, amount, key)
  S->>PG: BEGIN
  S->>PG: lock the auction row
  Note over S,PG: competing bids for this auction wait here
  S->>PG: read latest auction state
  S->>PG: read authoritative "now" (after acquiring the lock)
  S->>S: validate: exists · LIVE · before deadline · not seller · amount rule · key not seen
  alt valid
    S->>PG: insert bid; update price, leader, version
    S->>PG: COMMIT
    S-->>API: accepted (committed state)
    API->>CM: publish bid.accepted (only after commit)
    CM-->>O: bid.accepted (version N+1)
    API-->>C: 201 + result
  else invalid
    S->>PG: ROLLBACK
    API-->>C: rejection with a machine-readable reason
  end
```

Why the ordering matters, briefly (you'll be asked to explain this in #12):

- **Lock, then read.** Reading before locking lets two requests both see $100 and both accept $105.
- **Clock after lock.** Time spent waiting in the lock queue must count against a late bidder.
- **Broadcast after commit.** If you broadcast first and the commit fails, every screen shows a bid that never happened.

## 6. WebSocket connection lifecycle

```mermaid
sequenceDiagram
  participant C as Client
  participant WS as /ws/auctions/{id}
  participant CM as Connection manager
  participant PG as PostgreSQL

  C->>WS: HTTP upgrade (Origin checked)
  WS->>WS: authenticate (mechanism decided in #8 / #14)
  alt not authorized
    WS-->>C: close with an application close code
  else ok
    WS->>CM: join room for auction
    WS->>PG: read snapshot (state + recent bids + version)
    WS-->>C: auction.snapshot (version N)
    loop while connected
      CM-->>C: committed events (version N+1, N+2, …)
      C->>WS: heartbeat / resync request
    end
    C--xWS: disconnect (network, tab closed)
    WS->>CM: leave room, clean up
    Note over C: client reconnects with backoff → new snapshot
  end
```

The snapshot/subscription race: if you read the snapshot and *then* join the room, an event committed in between is lost. Joining first is one fix, which then creates a second, smaller problem for the client to handle. Work out what that problem is in #17.

## 7. Background finalization

An in-process loop checks every few hundred milliseconds for `LIVE` auctions past their deadline and finalizes each one in its own transaction, using the **same row lock** as bidding.

Limits of in-process tasks once there are several instances:

- Every instance runs the loop. That's safe only if finalization re-checks state under the lock and is idempotent, so exactly one instance actually changes the row and announces the result.
- The loop dies with its process. Restart recovery relies on the next startup finding overdue auctions in the database.
- Polling adds up to one interval of delay. Fine for this project; at scale, a job queue or a scheduler that sleeps until the next deadline is better.

## 8. Failure scenarios (to complete as you implement)

| Scenario | Expected behaviour | Where it's handled |
|---|---|---|
| Two identical bids at once | Exactly one accepted | #12 |
| Bid commits, broadcast fails | State is correct; clients repair via version gap or periodic reconciliation | #15, #17 |
| Client disconnects mid-auction | Reconnect with backoff; fresh snapshot | #17, #21 |
| Server restarts with an expired LIVE auction | Finalized on startup | #16 |
| Bid and finalizer race at the deadline | Same lock; exactly one outcome | #16, #25 |
| Redis unavailable (P1) | Bids still commit; live updates pause; clients resync | #32 |

## 9. Scaling path

1. **One instance (MVP).** Correctness first.
2. **N stateless instances + Redis Pub/Sub (P1).** Any instance can serve any socket; the load balancer needs WebSocket support but not sticky sessions.
3. **Reliable events (P2).** Write events to an outbox table in the same transaction as the bid, then relay them. This closes the "committed but not published" gap.
4. **Database pressure.** PgBouncer for connection counts; read replicas for listings and snapshots.
5. **Replayable stream.** Redis Streams or Kafka, so reconnecting clients resume from a version instead of re-snapshotting.
6. **Hot auctions.** One row lock caps the throughput of a single auction. Beyond that, route each auction's writes to one owner and batch validation in memory, keeping PostgreSQL as the commit log.

## 10. Decisions

See [`decisions/`](decisions/). Accepted: ADR-001 (modular monolith), ADR-002 (PostgreSQL as source of truth), ADR-003 (WebSockets). Open, and yours to decide: ADR-004 (concurrency control), ADR-005 (HTTP vs WebSocket bid submission), ADR-006 (Redis Pub/Sub), ADR-007 (authentication mechanism), ADR-008 (async vs sync database access).
