# Unit of Work — UC Map

User Stories was skipped for this Inception pass (backend-only Stage 1). This maps UC-01..UC-19 (the requirements.md granularity) to units instead of stories — the direct substitute, per Units Generation Category Evaluation in `unit-of-work-plan.md`.

| UC | Title | Unit | Status |
|---|---|---|---|
| UC-01 | Split investment by allocation % | B2 | Narrow implementation exists (hardcoded stub); reworked by B2 |
| UC-02 | Auto-convert allocated money to position currency | B2 | Narrow implementation exists; reworked by B2 |
| UC-03 | Order preview table + confirm | B4 | TODO |
| UC-04 | Per-position buy price type (bid/ask/mid/manual) | B4 | TODO |
| UC-05 | Global settings page | B3 | TODO |
| UC-06 | Fetch portfolio from IBKR via button | B1 | **Complete** |
| UC-07 | First-visit login → redirect to IBKR → redirect home | B7 | TODO (rework) |
| UC-08 | Support any stock instrument, not only ETFs | B1 | **Complete** |
| UC-09 | Persist IBKR-fetched data locally | B1 | **Complete** |
| UC-10 | Auto-rebalance using live market value, manual override | B6 | TODO |
| UC-11 | Configurable source currency, skip conversion if same | B2 | TODO |
| UC-12 | Error if investing more than available | B2 | TODO |
| UC-13 | Manual price-type override (order-time + settings) | B4 | TODO |
| UC-14 | Auto-retry cancelled orders (max 3, configurable) | B5 | TODO |
| UC-15 | Step-by-step order status timeline | B5 | TODO |
| UC-16 | Order & rebalancing history, 3-month retention | B5 (orders), B6 (rebalancing) | TODO |
| UC-17 | Async execution with live status | B5 | TODO |
| UC-18 | Rebalance error if amount exceeds available money | B6 | TODO |
| UC-19 | Display cash balance per currency | B1 | **Complete** |

**Not UC-mapped** (cross-cutting groundwork, not a UC itself): B1.5 — required by AD-001/DRF adoption, decided during this Inception pass rather than originating from the UC backlog.

## Coverage Check

All 19 UCs assigned to exactly one primary unit (UC-16 spans two, by design — orders history vs. rebalancing history are genuinely separate data). No UC is unassigned.
