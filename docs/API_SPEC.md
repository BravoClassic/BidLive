# BidLive — REST API Specification

> **Author: Gerald** (issues #7–#11). Design each endpoint here before implementing it; FastAPI's generated OpenAPI docs (`/docs`) must match. The list below is the spec's proposal, not a final decision.

## Conventions to decide first

- Base path and versioning (`/api`, `/api/v1`?)
- Authentication scheme (ADR-007) and how it's sent
- Error body format (one shape for every error, with a stable machine-readable `code`)
- Money in requests and responses (integer cents? field naming?)
- Timestamps (ISO 8601 with offset? always UTC?)
- Pagination style for lists (limit/offset or cursor) and maximum page size
- Idempotency (header, body field or both; what a replay returns)

## Endpoint catalogue (proposed)

| Method | Path | Auth | Purpose |
|---|---|---|---|
| POST | `/api/auth/register` | — | Create an account |
| POST | `/api/auth/login` | — | Authenticate |
| POST | `/api/auth/logout` | user | End the session |
| GET | `/api/auth/me` | user | Current user |
| GET | `/api/auctions` | — | List auctions (filter by status) |
| POST | `/api/auctions` | user | Create a draft auction |
| GET | `/api/auctions/{auction_id}` | — | Auction detail / snapshot |
| POST | `/api/auctions/{auction_id}/start` | seller | DRAFT → LIVE |
| POST | `/api/auctions/{auction_id}/cancel` | seller | DRAFT → CANCELLED |
| GET | `/api/auctions/{auction_id}/bids` | — | Bid history |
| POST | `/api/auctions/{auction_id}/bids` | user (not seller) | Place a bid |
| GET | `/api/me/auctions` | user | Seller dashboard |
| GET | `/api/health` | — | Liveness (and DB reachability?) |
| WS | `/ws/auctions/{auction_id}` | user | Live room (see WEBSOCKET_PROTOCOL.md) |

## Per-endpoint template

Copy this block for each endpoint.

### `METHOD /path`

- **Auth / authorization:**
- **Request schema:**
- **Validation rules:**
- **Success response:** status + schema
- **Errors:** status · code · when
- **Idempotency:**
- **Notes:**

## Scenarios your design must answer

| Scenario | Status code | Error code | Body |
|---|---|---|---|
| Auction id doesn't exist | | | |
| Bid amount below the minimum | | | |
| Bid amount not an integer / negative / absurdly large | | | |
| Auction expired but not yet finalized | | | |
| Duplicate request (same idempotency key, same payload) | | | |
| Same idempotency key, different amount | | | |
| Not logged in | | | |
| Logged in, but not the seller (start/cancel) | | | |
| Seller bids on own auction | | | |
| Lost the race to a concurrent identical bid | | | |
| Unexpected database error | | | |
