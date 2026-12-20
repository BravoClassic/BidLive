# ADR-009: Frontend setup and Python dependency management

- **Status:** Accepted
- **Date:** 2026-12-19
- **Decider:** Gerald Akorli
- **Related issues:** [#1 — Initialize monorepo and development environment](https://github.com/BravoClassic/BidLive/issues/1)

## Context

BidLive needs a reproducible setup for a Next.js frontend and a FastAPI backend in one repository. The live room will receive frequent bid updates while much of the page stays unchanged. I want to understand what causes a render and how the client gets fresh auction state before adding optimizations.

## Decision

Use pnpm for the Next.js App Router frontend and uv for the Python 3.13 backend. Keep React Compiler and Cache Components off for the first version and revisit each independently.

## Alternatives considered

| Option | Pros | Cons |
|---|---|---|
| npm | Comes with Node.js and matches the commands in issue #1 | Switching would replace the existing pnpm lockfile and package manager pin |
| Yarn or Bun | Yarn offers multiple dependency layouts and Bun bundles additional tools | Neither solves a current problem with the pnpm setup |
| Biome | Combines formatting and linting | Would replace the Next.js ESLint configuration specified in #1 |
| Root-level `app/` and the default `@/*` alias | Fewer directories and familiar imports | The project name is absent from imports and source folders sit beside configuration |
| pip and venv | Familiar Python tools | Requires a separate workflow to lock dependencies and keep environments in sync |

## Rationale

### Frontend

- **App Router and strict TypeScript.** Use route layouts for the auction pages and keep the interactive room in a client component. Typed event handlers can catch mistakes such as treating a bid amount in cents as a string. Incoming WebSocket data still needs runtime validation.
- **Tailwind CSS and Turbopack.** Use the same spacing and typography utilities for auction cards and the live room. Keep the generated Tailwind integration with Turbopack so styling changes use the existing development command.
- **ESLint.** Keep the Next.js rules. A missing auction ID in a subscription effect's dependencies could leave a buyer listening to the previous room.
- **`src/` and `@bidlive/*`.** Keep application code separate from project configuration. The [TypeScript mapping](../../frontend/tsconfig.json) resolves `@bidlive/components/BidCard` under `frontend/src/` regardless of how deeply the importing route is nested.
- **React Compiler off.** Profile a bid update first. If the product image repeatedly renders with unchanged props, try manual memoization and compare the results before enabling automatic optimization.
- **Cache Components off.** Start with a fresh auction snapshot and live updates. Revisit caching for stable product descriptions once we know how edits invalidate them. This setting alone cannot guarantee fresh bids.
- **Keep [AGENTS.md](../../frontend/AGENTS.md).** Point coding assistants to the documentation bundled with the installed Next.js version so suggestions match the APIs I am learning.

### Dependency management

The [frontend manifest](../../frontend/package.json) pins pnpm and the [lockfile](../../frontend/pnpm-lock.yaml) records the dependency versions. pnpm can reuse package files across local projects. For the backend, [uv](https://docs.astral.sh/uv/guides/projects/) will manage the environment and lock dependencies for the [Python 3.13 target](../PROJECT_SPEC.md#7-technology-stack-evaluation). Backend initialization is a separate step in #1.

## Consequences

- Run `pnpm install --frozen-lockfile`, `pnpm lint` and `pnpm build` from `frontend/`. Use the same commands in CI and keep one frontend lockfile.
- Once the backend is initialized, track `pyproject.toml` and `uv.lock` in `backend/`. Recreate the environment with `uv sync --locked` and keep `.venv/` out of Git.
- Configure future test tools to resolve `@bidlive/*`. If shared packages later use that scope, check for name collisions before introducing them.
