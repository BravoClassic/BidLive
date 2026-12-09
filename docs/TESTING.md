# BidLive — Testing Strategy

Tests are written **with** each feature, not at the end. A feature isn't done until its tests pass locally (and in CI once #28 lands).

## 1. Layers

| Layer | Tool | Runs against | Owns |
|---|---|---|---|
| Unit | Pytest / Vitest | Pure functions | Bid amount rules, increment maths, lifecycle transitions, deadline checks, hashing/token helpers, idempotency decisions, winner selection, client reducer logic |
| Integration | Pytest + httpx | **Real PostgreSQL** | Registration, auth, auction CRUD, seller authorization, bid persistence, rollback, finalization, DB consistency |
| Concurrency | Pytest (asyncio or threads) | **Real PostgreSQL**, separate connections | Race scenarios below |
| WebSocket | Pytest + a WS client | Running app | Connect, auth, snapshot, delivery, isolation, cleanup, recovery, stale events |
| End-to-end (P1) | Playwright | Full stack, two browser contexts | The complete auction workflow |
| Load (P1) | Async Python / Locust | Full stack | Throughput, latency percentiles, consistency under load |

**Never use SQLite for these tests.** It has no row-level locks, so a passing concurrency test would prove nothing.

## 2. Required concurrency scenarios

For each test you write, keep this structure in a docstring: initial conditions → action → expected outcome → why it matters → how the assertion proves it → what a failure would mean.

| # | Scenario | Initial conditions | Expected outcome | Why it matters | Failure would indicate |
|---|---|---|---|---|---|
| C1 | Two identical bids at once | LIVE auction, current $100, increment $5; buyers A and B each send $105 simultaneously on separate connections | Exactly one accepted; the other rejected as too low; one bid row; leader matches the accepted bid | The headline race | Read-then-write without a lock; check happens outside the transaction |
| C2 | Many competing bids | N buyers send different amounts concurrently, in waves | Accepted bids strictly increase by ≥ increment in commit order; final price = max accepted | General serializability | Lost update; validation against stale state |
| C3 | Duplicate requests, same key | One buyer sends the same bid + key K times at once | One bid row, one broadcast; every response refers to the same bid | Retries and double-clicks are normal | Idempotency check not protected by the same lock or a constraint |
| C4 | Same key, different amount | Key reused with a new amount | Rejected with a specific error; original bid unchanged | Prevents ambiguous replays | Key scoped or compared incorrectly |
| C5 | Bid near the deadline | Deadline in ~300 ms; bids fired across it | Bids before the deadline accepted, after rejected; no stored bid at or after the deadline | Time is part of correctness | Clock read before acquiring the lock, or the client's clock trusted |
| C6 | Bid vs finalization | Deadline passes while bids and several finalizer calls run concurrently | Auction ENDED exactly once; winner = highest accepted bid; no bid after the end | Two writers, one row | Finalizer not using the same lock, or not re-checking |
| C7 | Bid after expiry | Deadline passed, finalizer hasn't run | Rejected as expired | Status alone is not enough | Validation trusts `status` without checking time |
| C8 | Consistency invariant | After any scenario | Auction's price, leader and bid count agree with the bid rows | Controlled redundancy stays correct | Partial updates; missing transaction |

Write a reusable **invariant checker** helper and call it at the end of every concurrency test.

## 3. WebSocket scenarios

- Valid client connects and receives a snapshot matching the database
- Missing or invalid credentials are refused; foreign origins are refused
- An accepted bid reaches every client in that room, and **none** in other rooms
- Disconnected clients are removed from the room
- A client that reconnects after missed bids gets the current state
- A stale or duplicate event doesn't overwrite newer client state (frontend reducer test)

## 4. End-to-end workflow (P1)

Seller logs in → creates auction → starts it → Buyer A and Buyer B join (separate browser contexts) → A bids → B bids higher → both see the new price → auction expires → correct winner shown to both → results persist after refresh.

## 5. Running tests

*To be completed as tooling is added (#1, #4, #24, #28).*

```bash
# backend
# frontend
# e2e
```

## 6. Results log

Record real runs here (date, command, pass/fail counts, notable failures). Never paste results you didn't run.

| Date | Suite | Result | Notes |
|---|---|---|---|
| | | | |
