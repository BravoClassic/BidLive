# ADR-006: Distribute events across instances with Redis Pub/Sub

- **Status:** Open — Gerald decides in #32 (P1)
- **Related issues:** #32, #33, #37

## Context

With two backend instances, a buyer on instance B must see a bid committed by instance A.

## Decision

*To be written by Gerald.*

## Alternatives to evaluate

| Option | Delivery | Consider |
|---|---|---|
| Redis Pub/Sub | At-most-once, no replay | Simple; missed messages must be repaired by snapshots |
| Redis Streams | Persistent, replayable, consumer groups | Clients could resume from an id; more moving parts |
| PostgreSQL `LISTEN/NOTIFY` | At-most-once, transactional (sent on commit) | No new service; payload size limit; one connection per listener |
| Transactional outbox + relay | Reliable publish after commit | Extra table and process (P2, #37) |

## Rationale / Consequences

*To be written by Gerald. Must state honestly what delivery guarantee the system provides.*
