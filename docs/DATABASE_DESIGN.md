# BidLive — Database Design

> **Author: Gerald** (issue #3, then #5 and #6). This file is a structured worksheet. Fill each section in, then request a review before writing any migration. The technical lead reviews; it does not pre-fill the design.

## 1. Entities

For each entity (start from User, Product, Auction, Bid, and decide whether you need more): what it represents, and which attributes are required versus optional.

| Entity | Represents | Attributes (type, nullable?) |
|---|---|---|
| | | |

Questions to answer:
- Do you need a separate Product, or are product fields part of Auction? What changes if one product can be auctioned twice?
- Is a rejected bid a fact worth storing? What are the costs either way?
- Does anything else need its own table (sessions, idempotency records, events for an outbox)?

## 2. Conceptual ER diagram

```mermaid
erDiagram
  %% Gerald: entities, relationships and cardinalities
```

For every relationship, state its cardinality and optionality in words. For example: "an auction has zero or more bids; a bid belongs to exactly one auction."

## 3. Logical schema

| Table | Primary key | Foreign keys | Candidate / unique keys | Notes |
|---|---|---|---|---|
| | | | | |

Explain:
- **Functional dependencies** for each table, and why the schema is in 3NF (or where, and why, it deliberately isn't).
- **Seller id on both Product and Auction:** necessary? What anomaly could duplication cause, and what does it buy you?
- **Controlled redundancy:** if Auction stores `current_price` and `highest_bidder` while Bid stores every bid, what keeps them consistent? Which is the source of truth for the winner?
- **Derived vs stored:** which values could be computed (bid count, minimum next bid, current price) and why would you store any of them?

## 4. Physical PostgreSQL schema

| Column | PostgreSQL type | Nullable | Default | Constraint |
|---|---|---|---|---|
| | | | | |

Decide and justify:
- Money representation (integer cents vs `NUMERIC`), and the range you need
- Timestamp types and time zones
- Status representation (enum type, text + check, lookup table)
- Check constraints that encode business rules
- Unique constraints (usernames, emails, idempotency keys, and anything that makes an impossible auction state unrepresentable)
- `ON DELETE` behaviour for each foreign key

## 5. Indexing strategy

| Query (who runs it, how often) | Index | Why |
|---|---|---|
| Finalizer: live auctions past their deadline | | |
| Bid history for an auction, newest first | | |
| Idempotency lookup | | |
| Marketplace listing by status | | |
| Seller dashboard | | |

## 6. Transaction and consistency notes

Which rows does a bid transaction read and write? Which constraints guarantee correctness even if application code has a bug?

## 7. Review log

| Date | Reviewer | Findings | Resolution |
|---|---|---|---|
| | | | |
