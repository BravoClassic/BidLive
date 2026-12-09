# BidLive — Development Plan

**Roles.** Gerald engineers the product: design, implementation, tests. Claude manages the project, explains concepts, reviews designs and code, and verifies acceptance criteria. Claude doesn't write feature code unless Gerald explicitly asks for a specific piece.

## 1. Effort estimate (honest version)

| Priority | Issues | Estimated hours |
|---|---|---|
| P0 | 29 | **68 h** |
| P1 | 7 | 20.5 h |
| P2 | 4 | 13 h |

| Milestone | P0 hours |
|---|---|
| 1. Foundation and System Design | 10 |
| 2. Authentication and Auction Management | 9.5 |
| 3. Real-Time Bidding Engine | 18.5 |
| 4. Frontend and User Experience | 16.5 |
| 5. Testing and Portfolio Delivery | 13.5 |

**The full P0 scope doesn't fit in one 18-hour weekend.** These estimates assume you're learning each concept while building it, with tests and a review per issue, which is the point of the project. Realistically, P0 is about **three focused weekends** (or two weekends plus weekday evenings). Track actual hours in each PR; re-plan after Weekend 1 with real data.

## 2. Critical path

The longest dependency chain through P0 work (≈ 34.5 h of strictly sequential work):

```mermaid
flowchart LR
  I2["2 · Architecture"] --> I3["3 · Data model"] --> I5["5 · Models + migrations"]
  I1["1 · Monorepo"] --> I4["4 · PostgreSQL"] --> I5
  I5 --> I7["7 · Registration"] --> I8["8 · Auth"] --> I9["9 · Auction APIs"] --> I10["10 · Lifecycle"]
  I10 --> I11["11 · Bid validation"] --> I12["12 · Concurrency-safe bids"] --> I15["15 · Broadcast after commit"]
  I8 --> I14["14 · WS rooms"] --> I15
  I15 --> I17["17 · Resync"] --> I21["21 · Frontend WS state"] --> I30["30 · README"] --> I31["31 · Demo + resume"]
  I12 --> I13["13 · Idempotency"]
  I15 --> I16["16 · Finalization"]
  I1 --> I18["18 · Design system"] --> I19["19 · Auth + marketplace UI"] --> I20["20 · Live room"] --> I21
```

Work that can run in parallel with the backend critical path: #18 (design system) any time after #1, and #3/#4 side by side.

## 3. Smallest demo-ready vertical slice

If time runs short, build exactly this, in this order. Each step is demoable.

| Step | Outcome | Issues (scope may be trimmed) |
|---|---|---|
| 1 | Create an auction | #1, #3, #4, #5, #9 (create only) |
| 2 | Start it | #10 (start only) |
| 3 | Two independent buyers | #6 seeded accounts + #7/#8 login |
| 4 | Competing bids | #11 |
| 5 | Real-time broadcast | #14, #15 + minimal room (#20/#21 core) |
| 6 | No inconsistent state | #12 + scenario C1 from #25 |
| 7 | Auto-finalize | #16 |
| 8 | Correct winner shown | #20 results block |

Deferred until the slice works: Redis, UI polish, extra auth features, deployment, P2.

## 4. Schedule

| Block | Budget | Target issues | Exit criterion |
|---|---|---|---|
| W1 Sat AM — Foundation | 3 h | #1, #2, #3 (start #4) | Apps run; architecture explained back; ER draft reviewed |
| W1 Sat PM — Backend | 4 h | #4, #5, #7, #8 | Migrations round-trip; login works |
| W1 Sat Eve — Real time | 3 h | #9, #10, start #11 | Seller can create and start an auction via API |
| W1 Sun AM — | 5 h | #11, #12, (#6) | Bids validated; C1 race test passes |
| W1 Sun PM — | 3 h | #14 (start) | Review + re-plan with actual hours |
| Weekend 2 | 18 h | #13, #14, #15, #16, #17, #18, #19, #20 | Two browsers bid live; auctions auto-end |
| Weekend 3 | 18 h | #21, #22, #24, #25, #26, #30, #31 | P0 complete; README + demo |
| After | — | P1, then P2 | Extended portfolio version |

The `Sprint` field on the board uses the W1 blocks for the original plan; update it as you re-plan.

## 5. Per-issue workflow

1. **Briefing.** Claude presents the issue: objective, dependencies, learning goals, criteria, docs, estimate.
2. **Concept check.** Claude asks one question at a time until the core idea is clear.
3. **Design proposal.** For architectural issues, you propose; Claude reviews; you refine.
4. **Implementation.** You write it. Claude explains, points to APIs, offers pseudocode or small unrelated examples, and helps read errors.
5. **Debugging.** Progressive hints. Direct fixes only when you ask.
6. **Code review.** Findings are labelled BLOCKER / MAJOR / MINOR / SUGGESTION, each with why it matters.
7. **Verification.** Each acceptance criterion is checked against real test output.
8. **Pull request.** Title, summary, details, test evidence, limitations, `Closes #N` only if every criterion is met. Merge only with your authorization.
9. **Completion.** Criteria ticked, issue closed, board → Done, next issue picked.

### Branches and commits

- One branch per issue (or tight group): `feature/7-user-registration`, `feature/12-transactional-bidding`, `test/25-concurrency-testing`, `docs/30-readme`
- Conventional commits: `feat(auth): …`, `fix(auction): …`, `test(bidding): …`, `docs(architecture): …`
- No artificial commits; commit when there's a real, coherent change
- `main` protected once CI exists (#28): PR required, checks must pass

## 6. GitHub setup

All project administration is scripted in `scripts/github/` (`setup.py`, `backlog.py`, `resources.py`).

| Item | How |
|---|---|
| Repository | Create an empty public repo `BravoClassic/BidLive`, then push this scaffold (see the steps below) |
| Labels (17), milestones (6), issues (38, assigned, with dependencies) | `python3 scripts/github/setup.py` |
| Project board with statuses, 6 custom fields and 5 views | same script |
| Branch protection | After #28: Settings → Branches → protect `main` (require PR + status checks) |

Order: create the repo → push the scaffold commit(s) → **run the setup script before opening any PR** (so issue numbers match the planning numbers #1–#38) → start #1 on a branch.

```bash
gh repo create BravoClassic/BidLive --public --description "Real-time auction platform — FastAPI, PostgreSQL, WebSockets, Next.js"
git remote add origin https://github.com/BravoClassic/BidLive.git
git push -u origin main
gh auth refresh -s project
python3 scripts/github/setup.py --owner BravoClassic --repo BidLive
```
