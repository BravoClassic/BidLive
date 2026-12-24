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
You would require two different terminal windows starting at the `bidlive/` root folder to spin up both `backend/` and `frontend/`

### Prerequisites

- Install Node.js v26.1.0
- Install uv
- Install Python 3.13 (installation managed by uv)
- Install pnpm 12.30.1

### Environment Configuration

- Copy the `.env.example` to `backend/` which is located in the root of Bidlive folder

```bash
cp .env.example backend/.env
```
- Application has default settings for the `.env` file. You can create one if you like.
NOTE: If you change the environment variables restart the server to effect the changes.

### Starting up the frontend
1. Change directory to frontend
```bash
cd frontend
```
2. Install packages and dependencies
```bash
pnpm install --frozen-lockfile
```
3. Launch frontend
```bash
pnpm dev
```
4. Visit the frontend URL and you should see the BidLive Placeholder

[http://localhost:3000](http://localhost:3000)


### Starting up the backend

1. Change directory to backend
```bash
cd backend
```
2. Install packages and dependencies
```bash
uv sync --locked
```
3. Launch web application
```bash
uv run uvicorn app.main:app --reload
```
4. Visit the backend URL
[http://127.0.0.1:8000/api/health](http://127.0.0.1:8000/api/health)

You should receive a JSON response and a HTTP 200 OK
```json
{"status":"ok"}
```


## Testing

### Frontend

- Change directory to frontend
```bash
cd frontend
```

#### Linting
- Run the following lint command
```bash
pnpm lint
```

#### Building frontend

- Run the following build command
```bash
pnpm build
```


### Backend

- Change directory to backend
```bash
cd backend
```
#### Backend Integration Testing
- Run the pytest command
```bash
uv run pytest
```
#### Formatting

- Implementing formatting for code files (verifies checking without modifying files)
```bash
uv run ruff format --check
```
- Formatting to see proposed changes
```bash
uv run ruff format --diff
```
- Implementing formatting suggestions
```bash
uv run ruff format
```

#### Linting

- Run lint command to displaying potential code violations
```bash
uv run ruff check
```
- Linting command fixing code violations
```bash
uv run ruff check --fix
```


## License

MIT — see [LICENSE](LICENSE).
