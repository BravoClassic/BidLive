# BidLive — Real-Time Auction Platform

> 🚧 **In development.** This README describes the goal and the plan. Features are listed as done only once they are implemented, tested and merged.

BidLive is a full-stack, real-time auction platform. Sellers host timed auctions; buyers place competing bids in a live room and see every accepted bid, the countdown and the winner without refreshing.

The engineering centerpiece is the bidding engine, built to answer one question:

**How can many users bid at the same moment while everyone sees one consistent auction state and the correct winner?**

BidLive is a real-time auction engine and marketplace prototype. It is not a Whatnot clone: there is no video streaming, payment processing or shipping.

## Planned stack

Next.js · TypeScript · Tailwind CSS · shadcn/ui · FastAPI · Python · PostgreSQL · SQLAlchemy · Alembic · native WebSockets · Redis Pub/Sub (P1) · Pytest · Vitest · Playwright · Docker Compose · GitHub Actions

## Project documents

| Document | Contents |
|---|---|
| [PROJECT_SPEC.md](docs/PROJECT_SPEC.md) | Objectives, requirements, MVP scope, user stories, stack evaluation |
| [ARCHITECTURE.md](docs/ARCHITECTURE.md) | Proposed architecture and diagrams (MVP vs multi-instance) |
| [DEVELOPMENT_PLAN.md](docs/DEVELOPMENT_PLAN.md) | Milestones, estimates, critical path, workflow |
| [DATABASE_DESIGN.md](docs/DATABASE_DESIGN.md) | Data model (designed in issue #3) |
| [API_SPEC.md](docs/API_SPEC.md) | REST API contract (designed in issues #8–#11) |
| [WEBSOCKET_PROTOCOL.md](docs/WEBSOCKET_PROTOCOL.md) | Real-time protocol (designed in issues #14–#17) |
| [TESTING.md](docs/TESTING.md) | Test strategy and required scenarios |
| [decisions/](docs/decisions/) | Architecture decision records |

## Status

Progress is tracked on the GitHub Project **BidLive — Real-Time Auction Platform**.

## Local Development

### Starting Up the frontend

```
pnpm dev
```

### Starting up the backend

1. Change directory to backend
```
cd backend
```
2. Install your virtual environment
```
uv venv --python 3.13
```
3. Install web application packages using uv
```
uv sync
```
4. Activate the virtula environment
```
source .venv/bin/activate
```
5. Launch web applicattion
```
uv run uvicorn app.main:app --reload
```

Optional: 
- Run ruff for linting and formatting
```
ruff check # linting check
```
```
ruff check --fix # linting fix
```
```
ruff format # formatting
```

## Testing
### Frontend


### Backend
1. Change directory to backend
```
cd backend
```
2. Run the pytest command
```
uv run pytest
```


## License

MIT — see [LICENSE](LICENSE).
