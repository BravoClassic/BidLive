# ADR-004: Concurrency-control strategy for bids and finalization

- **Status:** Open — Gerald decides in #12
- **Related issues:** #11, #12, #16, #25

## Context

Two buyers submit $105 on a $100 auction (increment $5) at the same instant. A naive read-then-write lets both read $100, both pass validation, and both write. Finalization at the deadline must not interleave with an in-flight bid.

## Decision

*To be written by Gerald.*

## Alternatives to evaluate

| Option | Idea | Questions to answer |
|---|---|---|
| Pessimistic: `SELECT … FOR UPDATE` on the auction row | Serialize writers per auction | What's the lock's scope and duration? Can it deadlock here? What's the throughput ceiling? |
| Optimistic: version check on `UPDATE … WHERE version = :seen` | Detect conflicts, retry | How often would hot auctions conflict? Who retries, and how many times? |
| Atomic conditional update (`UPDATE … WHERE current_price < :amount …`) | One statement does check + write | Can it express every rule (deadline, seller, first bid)? How do you insert the bid row atomically? |
| `SERIALIZABLE` isolation | Database detects anomalies | What do serialization failures look like, and how do you retry them? |
| Unique constraints as a backstop | Database rejects impossible states | Which invariants can a constraint express? |

## Rationale / Consequences

*To be written by Gerald.*
