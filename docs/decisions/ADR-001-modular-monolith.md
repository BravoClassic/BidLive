# ADR-001: Build a modular monolith

- **Status:** Accepted (project constraint)
- **Date:** 2026-12-09
- **Related issues:** #2

## Context

BidLive is a weekend MVP built by one engineer. The hard problem is correctness inside one auction, not organizational scale. Real-time updates must eventually work across several processes.

## Decision

One FastAPI codebase with internal modules (core, db, models, schemas, services, api, websocket), deployed as one or more identical processes.

## Alternatives considered

| Option | Pros | Cons |
|---|---|---|
| Microservices (auth, auctions, bidding, realtime) | Independent deploys and scaling | Distributed transactions, network failures between services, far more infrastructure; obscures the core problem |
| Unstructured monolith | Fastest to start | Business rules leak into routes; hard to test and explain |

## Rationale

One process and one database transaction per bid make correctness tractable. Clear module boundaries keep a future split possible without paying for it now.

## Consequences

- Scale by running more identical instances (P1), not by splitting services.
- Module boundaries must be enforced by convention and review.
