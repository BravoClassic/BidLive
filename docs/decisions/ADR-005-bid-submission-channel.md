# ADR-005: Submit bids over HTTP or over the WebSocket?

- **Status:** Open — Gerald decides in #11 / #14
- **Related issues:** #11, #14, #15, #21

## Context

Bids could arrive as `POST /api/auctions/{id}/bids` or as a message on the already-open socket. Either way, accepted bids are broadcast over WebSockets after commit.

## Decision

*To be written by Gerald.*

## Alternatives to evaluate

| Option | Consider |
|---|---|
| HTTP for bids, WebSocket for broadcasts | Status codes, idempotency headers, easy testing, works while the socket reconnects; one extra request per bid |
| WebSocket for bids and broadcasts | Lower latency on an open socket; you must build request/response correlation, per-message auth and errors yourself |
| Both | Flexibility; two code paths to secure and test |

## Rationale / Consequences

*To be written by Gerald.*
