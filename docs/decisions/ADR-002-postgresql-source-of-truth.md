# ADR-002: PostgreSQL is the authoritative source of auction state

- **Status:** Accepted (project constraint)
- **Date:** 2026-12-09
- **Related issues:** #3, #12, #32

## Context

Auction outcomes must be correct under concurrency and survive restarts. Several components (HTTP handlers, the finalizer, later several instances) read and change the same auction.

## Decision

Every auction outcome (accepted bids, current price, leader, status, winner) is decided and stored in PostgreSQL transactions. Caches, in-memory rooms and Redis only carry *notifications* of committed changes.

## Alternatives considered

| Option | Pros | Cons |
|---|---|---|
| In-memory state per auction (actor per auction) | Very fast | Lost on crash; needs single-owner routing across instances |
| Redis as primary state (Lua scripts) | Fast atomic operations | Weaker durability guarantees; a second consistency model to explain |

## Rationale

PostgreSQL gives ACID transactions, row-level locks, constraints that encode business rules, and durability, all of which are needed for the core question and are standard industry practice.

## Consequences

- Bid throughput per auction is bounded by row-lock serialization (measure it in #29).
- Clients must be able to rebuild their view from the database at any time (snapshots).
