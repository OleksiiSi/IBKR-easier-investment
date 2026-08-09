# Unit of Work Dependencies

## Dependency Graph

```mermaid
flowchart TD
    B1["B1 - Portfolio Fetch and Persistence<br/>COMPLETE"]
    B15["B1.5 - Service Layer and DRF Migration<br/>Implementation-ready"]
    B2["B2 - Allocation Engine Rework<br/>roadmap-level"]
    B3["B3 - Settings<br/>roadmap-level"]
    B4["B4 - Order Preview and Price Types<br/>roadmap-level"]
    B5["B5 - Async Order Execution Engine<br/>roadmap-level"]
    B6["B6 - Rebalancing Engine<br/>roadmap-level"]
    B7["B7 - Auth Redirect Rework<br/>roadmap-level, isolated"]

    B1 --> B15
    B15 --> B2
    B1 --> B4
    B2 --> B4
    B4 --> B5
    B1 --> B6
    B2 --> B6
    B5 -.->|"documented exception:<br/>B6 reuses B5's execution engine"| B6
    B3 -.->|"defaults price type for"| B4

    style B1 fill:#4CAF50,stroke:#1B5E20,stroke-width:3px,color:#fff
    style B15 fill:#FFA726,stroke:#E65100,stroke-width:3px,color:#000
    style B2 fill:#BDBDBD,stroke:#424242,stroke-width:2px,color:#000
    style B3 fill:#BDBDBD,stroke:#424242,stroke-width:2px,color:#000
    style B4 fill:#BDBDBD,stroke:#424242,stroke-width:2px,color:#000
    style B5 fill:#BDBDBD,stroke:#424242,stroke-width:2px,color:#000
    style B6 fill:#BDBDBD,stroke:#424242,stroke-width:2px,color:#000
    style B7 fill:#BDBDBD,stroke:#424242,stroke-width:2px,color:#000
```

## Dependency Table

| Unit | Depends On | Change Type | Change Reason |
|---|---|---|---|
| B1.5 | B1 | Major | Refactors B1's already-shipped code into the new service/DRF structure |
| B2 | B1.5 | Major | Must target `services.py` from the start (explicit instruction) |
| B3 | — | New | Independent — no dependency on B1.5/B2, though its reset-scope decision references B1/B5/B6 models existing |
| B4 | B1, B2 | Major | Needs B1's instruments + B2's currency conversion for a real preview payload |
| B5 | B4 | Major | Built once B4 defines what an order submission looks like |
| B6 | B1, B2, B5 | Major | Needs B1's market values, B2's allocation math, and reuses B5's execution engine (documented cross-service dependency, per `services.md`) |
| B7 | — | New | Isolated — nothing depends on it, it depends on nothing else in this list; sequenced last because it blocks nothing else |

## Sequencing Note

B3 has no hard technical dependency and could theoretically be built anytime after B1.5 — it's sequenced where it is (after B2, before B4) because B4's price-type default reads from it and B5's max-retry-attempts default reads from it, so building it before those two avoids a placeholder default. It does not block B2.

## Critical Path

**B1 → B1.5 → B2 → B4 → B5 → B6**, with B3 slotted in before B4 (its consumer) and B7 fully independent, sequenced last.
