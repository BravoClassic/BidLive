# ADR-011: Environment Configuration and Settings Management

- **Status:** Proposed
- **Date:** 2026-12-22
- **Decider:** Gerald Akorli
- **Related issues:** [#1 — Initialize monorepo and development environment](https://github.com/BravoClassic/BidLive/issues/1)

## Context

BidLive requires a consistent approach to managing application configuration across development, testing and production environments.

Retrieving environment variables independently throughout the application would introduce duplicated configuration logic, inconsistent validation and additional maintenance overhead.

## Decision

Centralize backend configuration in `app/core/config.py` using Pydantic Settings. Retrieve application settings through FastAPI's dependency injection system and cache the settings instance using `lru_cache`.

Maintain a version-controlled `.env.example` containing safe example values while excluding `.env` from version control.

## Alternatives considered

| Option | Advantages | Disadvantages |
|---|---|---|
| Directly access `os.environ` | Simple and requires no additional dependencies | Requires manual type conversion and validation |
| Hardcode configuration values | Simple initial implementation | Difficult to maintain across environments and unsuitable for secrets |
| Initialize settings on every request | Allows configuration to be re-evaluated | Introduces repeated parsing and validation |
| Pydantic Settings with caching | Centralized validation, type conversion and reusable settings | Additional dependency and potential stale configuration |

## Rationale

### Centralized configuration

Centralizing configuration establishes a single location for defining application settings, default values and validation requirements.

This improves maintainability and follows the Don't Repeat Yourself (DRY) principle by eliminating duplicated configuration logic across application modules.

### Typed settings and validation

Environment variables are retrieved as strings. Pydantic Settings provides type conversion, validation and support for additional constraints on configuration values.

Defining expected types allows invalid configuration values to be detected when the settings object is initialized, reducing the risk of configuration-related runtime failures.

### Configuration caching

Application settings are expected to remain relatively consistent throughout the lifetime of an application process.

Using `lru_cache` allows subsequent requests to reuse an existing settings instance, avoiding repeated environment variable parsing, object initialization and validation.

The trade-off is that changes to configuration values may require restarting the application or explicitly invalidating the cache.

### Secret management

The `.env.example` file documents the environment variables supported by the application and provides safe example values for developers.

The `.env` file may contain environment-specific credentials, API keys and other sensitive information. Excluding it from version control reduces the risk of accidentally exposing sensitive configuration.

### Environment variable precedence

Among the configuration sources currently used by BidLive, operating system environment variables take precedence over values defined in `.env`, followed by application defaults.

This allows deployment environments to override local configuration without modifying the application source code.

## Consequences

- Configuration changes can be managed centrally.
- Application modules can consume validated and typed settings.
- Repeated settings initialization is avoided.
- Developers can identify supported configuration variables through `.env.example`.
- Cached settings may become stale when environment variables change.
- Each application process maintains its own settings cache.
- Configuration validation currently occurs when settings are first requested.
- Startup validation should be reconsidered when required external dependencies are introduced.

## References

- [FastAPI — Settings and Environment Variables](https://fastapi.tiangolo.com/advanced/settings/)
- [Pydantic Settings — Settings Management](https://docs.pydantic.dev/latest/concepts/pydantic_settings/)
- [Python — functools.lru_cache](https://docs.python.org/3/library/functools.html#functools.lru_cache)
- [The Twelve-Factor App — Configuration](https://12factor.net/config)