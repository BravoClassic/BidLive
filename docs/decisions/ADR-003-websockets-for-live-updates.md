# ADR-003: Use WebSockets for live updates

- **Status:** Accepted (project constraint)
- **Date:** 2026-12-09
- **Related issues:** #14, #15, #17

## Context

Everyone in an auction room must see each accepted bid within a fraction of a second, along with countdown changes and the final result.

## Decision

Native WebSockets, one connection per open auction room, carrying a typed, versioned event protocol.

## Alternatives considered

| Option | Pros | Cons |
|---|---|---|
| Short polling | Trivial | Latency up to the poll interval; load grows with viewers even when nothing changes |
| Long polling | Works everywhere | Reconnect churn; awkward ordering |
| Server-Sent Events | Simple, auto-reconnect, HTTP-native | Server → client only; bids still need HTTP (that's fine, see ADR-005) |
| Socket.IO | Rooms and reconnection built in | Extra protocol and library; hides the fundamentals this project is meant to teach |

## Rationale

Low latency, and a direct way to learn connection lifecycle, rooms and ordering. SSE is a legitimate simpler alternative. Worth mentioning in interviews.

## Consequences

- You own reconnection, heartbeats and resync logic.
- Load balancers must support WebSocket upgrades.
