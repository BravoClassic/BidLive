# ADR-007: Authentication mechanism for HTTP and WebSockets

- **Status:** Open — Gerald decides in #8
- **Related issues:** #7, #8, #14, #34

## Context

The same identity must protect REST endpoints and the WebSocket handshake. Browsers can't set custom headers on `new WebSocket(...)`, but they do send cookies and an `Origin` header. The frontend (port 3000) and API (port 8000) run on different origins locally.

## Decision

*To be written by Gerald.*

## Alternatives to evaluate

| Option | Strengths | Risks to address |
|---|---|---|
| Short-lived JWT access token sent as `Authorization: Bearer` | Stateless, simple API testing | Where does the browser keep it (memory, `sessionStorage`, `localStorage`), and what does XSS expose? How does the WS authenticate (first message, query param, short-lived ticket)? Logout and revocation? |
| HttpOnly session cookie (server-side session or signed token) | Not readable by JS; sent automatically on WS handshake | CSRF protection, `SameSite`, CORS with credentials, cross-port development |
| One-time WebSocket ticket from an authenticated HTTP call | Keeps long-lived tokens out of URLs | Extra endpoint and storage for tickets |

## Rationale / Consequences

*To be written by Gerald, including token lifetime, storage, logout behaviour and WebSocket authentication.*
