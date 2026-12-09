# BidLive — Project Specification

| | |
|---|---|
| Owner and engineer | Gerald Akorli |
| Technical lead (planning, review) | Claude |
| Status | Planning — no application code yet |
| Last updated | 2026-12-09 |

## 1. Objectives

1. Build a working real-time auction platform: sellers run timed auctions, buyers bid in a live room, and everyone sees the same state.
2. Make the bidding engine provably correct under concurrency, so simultaneous bids never produce two winners, late bids or a winner who isn't the highest bidder.
3. Learn, and be able to explain in interviews: transactions and locking, WebSockets, state synchronization, authentication, and testing concurrent systems.
4. Produce a portfolio project whose README, tests and measured benchmarks speak for themselves.

**Core question:** how can many users bid at the same moment while everyone sees one consistent auction state and the correct winner?

## 2. Scope and priorities

| Priority | Meaning | Rule |
|---|---|---|
| **P0** | Essential MVP | Must work end to end on its own, with no P1/P2 code |
| **P1** | Portfolio improvements | Only after the P0 vertical slice works |
| **P2** | Optional extensions | Nice to have; never delays P0 or P1 |

### P0 — MVP

- Accounts: register, log in, log out, server-verified identity on HTTP and WebSocket
- Auctions: create (title, description, image URL, starting price, increment, duration), start, cancel a draft; lifecycle `DRAFT → LIVE → ENDED` and `DRAFT → CANCELLED`
- Bidding engine: server-authoritative validation, integer-cent money, idempotency, concurrency safety with row locking
- Real time: per-auction WebSocket rooms, an initial snapshot, broadcasts only after commit, a typed event protocol
- Recovery: reconnection with exponential backoff, version-based gap detection, snapshot resync, periodic reconciliation
- Countdown and finalization: server deadline, background finalizer, idempotent, survives restarts, works with no clients connected
- Pages: marketplace, live room (with results), seller dashboard, create auction, login/register
- Tests: unit, PostgreSQL integration, concurrency, WebSocket
- Docs: README and architecture

### P1 — after the MVP works

Redis Pub/Sub across multiple instances · Playwright E2E · GitHub Actions CI · benchmarks · rate limiting and hardening · responsiveness and accessibility pass

### P2 — optional

Anti-sniping extensions · live participant counts · transactional outbox · public deployment

### Out of scope

Payments, card storage, video streaming, shipping, inventory, messaging, ML recommendations, mobile apps, crypto, fraud detection, Kubernetes, Kafka, microservices, multi-region. The README must state plainly that BidLive has no video.

## 3. Functional requirements

### 3.1 Authentication (P0)
- FR-1 A visitor can register with a unique username, email and password.
- FR-2 A user can log in and log out; sessions or tokens expire.
- FR-3 Protected endpoints and WebSocket connections reject unauthenticated requests.
- FR-4 The server derives identity from verified credentials, never from client-supplied user ids.
- FR-5 Any user can act as both buyer and seller; there is no role system.

### 3.2 Auctions (P0)
- FR-6 A user can create an auction in `DRAFT` with title, description, image URL, starting price, minimum increment and duration.
- FR-7 Only the seller can start or cancel their auction. Allowed transitions: `DRAFT → LIVE`, `DRAFT → CANCELLED`, `LIVE → ENDED` (system only).
- FR-8 Starting an auction sets its start time to server time and its end time to start + duration.
- FR-9 Invalid transitions are rejected with a clear error.

### 3.3 Bidding (P0)
- FR-10 Only authenticated non-sellers can bid on a `LIVE` auction before its deadline.
- FR-11 **First-bid rule:** the first bid must be ≥ the starting price. **Every later bid** must be ≥ current highest bid + minimum increment.
- FR-12 Example: start $100, increment $5, current $120 → $125 accepted; $130 accepted if it still meets the minimum when processed; $121 and $120 rejected; any bid after expiry rejected; any bid by the seller rejected.
- FR-13 Each bid carries an idempotency key; a retry of the same request must not create a second bid.
- FR-14 The bidder learns whether the bid was accepted, or why it was rejected.
- FR-15 Two identical simultaneous bids: exactly one is accepted.

### 3.4 Real time (P0)
- FR-16 Each auction has an isolated room; joining sends an authoritative snapshot.
- FR-17 Participants receive `auction.started`, `bid.accepted` and `auction.ended` events, only after the change is committed.
- FR-18 Every event carries an id, type, auction id, server timestamp, state version and payload; no emails or tokens.
- FR-19 Clients show connection status, reconnect with backoff, ignore duplicates and stale versions, and resync on gaps or periodically.

### 3.5 Countdown and finalization (P0)
- FR-20 The UI counts down to the server-defined deadline.
- FR-21 The backend ends expired auctions on its own, including after a restart and with no clients connected.
- FR-22 The winner is the highest bidder in committed state; no bids → no winner. Results persist.

### 3.6 Pages (P0)
- FR-23 Marketplace with auction cards (image, title, seller, price, status, time left) and live/ended filter.
- FR-24 Seller dashboard (my auctions by status, create, start, view results).
- FR-25 Results: final price, winner, number of bids, bid history, start and end times.

## 4. Non-functional requirements

| Area | Requirement |
|---|---|
| Correctness | Zero accepted invalid bids and zero inconsistent winners under concurrent load |
| Money | Integer cents (or `Decimal`) end to end; no floats |
| Latency (local target) | p95 bid processing < 250 ms; p95 event propagation < 500 ms at 100 WebSocket clients |
| Reliability | Clients converge to server state after disconnects, duplicates or gaps |
| Security | Hashed passwords, protected endpoints, restricted CORS and WS origins, safe errors, env-based secrets, input-size limits |
| Operability | Runs locally with no paid services; one command per service |
| Maintainability | Modular monolith with clear service boundaries; lint and formatting enforced; ADRs for key decisions |
| Testability | Concurrency tests run against real PostgreSQL, never SQLite |
| Accessibility | Keyboard-usable controls, labelled inputs, `aria-live` for price changes, sufficient contrast |

Latency targets are aspirations to measure against, not guarantees.

## 5. User stories

| Id | As a… | I want to… | So that… | Priority |
|---|---|---|---|---|
| US-1 | visitor | create an account | I can buy and sell | P0 |
| US-2 | seller | create a draft auction and start it when ready | I control when bidding opens | P0 |
| US-3 | seller | watch bids arrive live | I know how my auction is going | P0 |
| US-4 | buyer | browse live auctions | I can find something to bid on | P0 |
| US-5 | buyer | see the current price, minimum next bid and time left | I can bid sensibly | P0 |
| US-6 | buyer | bid with one tap, or enter an amount | bidding is fast | P0 |
| US-7 | buyer | be told immediately why a bid failed | I can try again correctly | P0 |
| US-8 | buyer | know if I'm the highest bidder | I know whether to bid again | P0 |
| US-9 | buyer on a flaky network | have the room recover by itself | I never act on stale prices | P0 |
| US-10 | any user | see the final price, winner and bid history | the outcome is transparent | P0 |
| US-11 | operator | run several backend instances | the platform can scale out | P1 |
| US-12 | buyer | have late bids extend the clock | sniping isn't rewarded | P2 |

## 6. Acceptance criteria for the MVP

The MVP is done when all of these are demonstrably true:

- [ ] The app runs locally from documented commands
- [ ] PostgreSQL stores users, auctions and bids
- [ ] Users authenticate (or use seeded demo accounts)
- [ ] A seller creates and starts an auction
- [ ] Two independent browser sessions bid on it
- [ ] Invalid bids are rejected with a reason
- [ ] Concurrent identical bids yield exactly one acceptance (proven by a test)
- [ ] Accepted bids appear on both screens over WebSockets
- [ ] The countdown is visible and matches the server deadline
- [ ] The auction finalizes by itself and shows the correct winner
- [ ] Results persist after a page refresh and a server restart
- [ ] A disconnected client recovers the current state
- [ ] Critical tests pass
- [ ] The README explains the architecture
- [ ] Gerald can demo and explain every part

## 7. Technology stack evaluation

Current versions checked on 2026-12-09. Pin exact versions in lockfiles when you scaffold (issue #1).

| Component | Choice | Why it fits | Main alternatives | Verdict |
|---|---|---|---|---|
| Frontend framework | **Next.js 16** (App Router) + React 19 + TypeScript | File routing, built-in build tooling, strong job-market signal; TypeScript catches protocol mismatches | Vite + React Router (lighter, no server features), SvelteKit | **Keep**, but build the live room as a client component. You need very little server rendering |
| Styling / UI | **Tailwind CSS 4** + **shadcn/ui** | Fast, consistent design system; shadcn copies components into your repo so you own them | CSS Modules, Mantine, Chakra | **Keep** |
| Backend | **FastAPI** (Python 3.13) | Async-native, so HTTP and WebSockets share one event loop; Pydantic validation; automatic OpenAPI | Django + Channels (heavier), Node/NestJS, Go | **Keep**: it plays to your Python strength |
| Real time | **Native WebSockets** | Bidirectional, low-latency, no extra protocol; teaches the fundamentals | Server-Sent Events (one-way, simpler), Socket.IO (adds a protocol and fallbacks), polling | **Keep**; ADR-003 |
| Database | **PostgreSQL 18** | Real transactions, `SELECT … FOR UPDATE`, rich constraints, MVCC | MySQL, SQLite (no row locks — unsuitable for the concurrency tests) | **Keep**. PostgreSQL 19 came out on Nov 19, 2026; 18 is the safer pick until drivers and hosting catch up |
| ORM / migrations | **SQLAlchemy 2.1** + **Alembic** | Explicit transactions and `with_for_update()`, typed models, industry standard | SQLModel (thinner layer over SQLAlchemy), raw SQL with asyncpg | **Keep** |
| DB driver | **asyncpg** (via SQLAlchemy async) | Fast, mature, async | psycopg 3 (sync + async, very good) | Either works. Decide in #5 together with async vs sync |
| Events (P1) | **Redis 8 Pub/Sub** | Simple cross-instance fan-out | Redis Streams (durable, replayable), PostgreSQL `LISTEN/NOTIFY` (no new service), Kafka (overkill) | **Defer to P1**. Seriously consider `LISTEN/NOTIFY` as the simpler first step |
| Auth | **JWT** (PyJWT) or **server sessions** | See ADR-007 in #8 | Cookie session + CSRF token; OAuth providers (out of scope) | Decide in #8 |
| Password hashing | **Argon2id** via `pwdlib` | Current FastAPI docs and OWASP recommendation | bcrypt (fine, older) | **Argon2id** |
| Backend tests | **Pytest** + pytest-asyncio + httpx | Fixtures fit DB setup and teardown well | unittest | **Keep** |
| Frontend tests | **Vitest** | Fast, Vite-native, Jest-compatible API | Jest | **Keep**; focus on pure state logic |
| E2E (P1) | **Playwright** | Multiple browser contexts per test, ideal for two-buyer scenarios | Cypress (single tab per test) | **Keep** |
| Load testing (P1) | **Async Python** (httpx + websockets) or **Locust** | Same language; Locust has a UI | k6 (great WebSocket support, JavaScript) | Start with a small async Python script; adopt Locust if you want dashboards |
| Infrastructure | **Docker Compose** | One command for PostgreSQL (and Redis later) | Native installs, Postgres.app | Use Compose for **data stores only** at first; run the apps natively for fast reloads |
| CI (P1) | **GitHub Actions** | Free for public repos; service containers for Postgres and Redis | CircleCI | **Keep** |
| Tooling | **uv**, **Ruff**, ESLint, Prettier | One fast tool each for Python packaging and linting | pip + venv, Black + isort + flake8 | **Keep** |

### Where complexity can sneak in, and the simpler path

1. **Redis before the MVP works.** A single instance with an in-memory connection manager is enough for P0. Redis solves only the multi-instance problem.
2. **Containerizing the apps on day one.** Hot reload, debugging and stack traces are easier natively. Compose for Postgres is enough until CI or deployment.
3. **Async SQLAlchemy pitfalls.** Implicit lazy loading raises errors in async code. Keep relationships explicit or skip them. The alternative, sync SQLAlchemy in FastAPI's threadpool, is simpler to reason about, but your WebSocket broadcasting and background finalizer are async, so mixing the two needs care. This is a decision for #5 (ADR).
4. **A repository layer over SQLAlchemy.** For this size, services can use the session directly. Add repositories only if a service becomes hard to test.
5. **Bidding over WebSockets.** Submitting bids over HTTP and broadcasting over WebSockets keeps one request/response path that's easy to test. This is a decision for ADR-005 in #11/#14.
6. **Next.js server features.** Server Actions and RSC data fetching add concepts you don't need for a live client-side room. Use client components plus a small API client.

### How the stack evolves with scale

Single instance (P0) → several stateless API instances behind a load balancer with Redis fan-out (P1) → durable events through a transactional outbox (P2) → PgBouncer for connections, read replicas for listings → Redis Streams or Kafka for replayable events → per-auction write routing if one auction becomes extremely hot. ARCHITECTURE.md §8 has the detail.

## 8. Risks

| Risk | Mitigation |
|---|---|
| 18 hours is not enough for every P0 issue | Build the vertical slice first (DEVELOPMENT_PLAN.md §3) |
| Learning async + locking + WebSockets at once | One concept per issue; Socratic checkpoints before coding |
| Flaky concurrency tests | Real Postgres; synchronize with barriers, not sleeps; run suites repeatedly |
| Scope creep into UI polish | UI polish is P1 (#23); the live room is the only page that must look great |
