# BidLive — WebSocket Protocol

> **Author: Gerald** (issues #14–#17, #21). Define the protocol here before implementing it, and keep the TypeScript types and Pydantic models in sync with this document.

## 1. Connection lifecycle

- Endpoint: `/ws/auctions/{auction_id}`
- Handshake checks (origin, authentication, authorization). What happens on failure, and which close code?
- Joining the room vs sending the snapshot: in which order, and why? (See ARCHITECTURE.md §6.)
- Heartbeats: who pings, how often, and what counts as dead?
- Cleanup on disconnect

## 2. Authentication

How does a browser prove identity on the socket (ADR-007)? What if the token expires mid-connection?

## 3. Envelope

Every server → client event includes:

| Field | Type | Meaning |
|---|---|---|
| `event_id` | | unique per event |
| `type` | | event type below |
| `auction_id` | | |
| `server_ts` | | server-generated time |
| `version` | | auction state version after the change |
| `payload` | | type-specific |

## 4. Event types

| Type | Direction | Audience (room / one user) | When | Payload |
|---|---|---|---|---|
| `auction.snapshot` | server → client | | | |
| `auction.started` | server → client | | | |
| `bid.accepted` | server → client | | | |
| `auction.ended` | server → client | | | |
| `bid.rejected` (optional) | | | | |
| `auction.cancelled` (optional) | | | | |
| `auction.extended` (P2) | | | | |
| `participants.updated` (P2) | | | | |
| client → server messages | | | | |

Check that no payload exposes emails, tokens or other private data.

## 5. Ordering and state synchronization

- What does the client do with `version <= current`? With `version == current + 1`? With `version > current + 1`?
- Events that arrive before the snapshot
- Periodic reconciliation: interval, and what it fetches

## 6. Reconnection

Backoff schedule (base, multiplier, cap, jitter), triggers (close, network back online, tab visible), and what is reset after a successful reconnect.

## 7. Errors and close codes

| Code | Meaning | Client behaviour |
|---|---|---|
| | | |
