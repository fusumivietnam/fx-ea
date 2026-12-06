# Strategy specification — public template
Status: unimplemented; precise proprietary entry/exit rules and parameters intentionally omitted.

Candidate families: price action, SMC/ICT, range and trend. Research timeframe H1 with optional higher-timeframe context; no validated edge claimed.

Each private strategy specification must define: ID/version, hypothesis and sources, symbol universe, timeframe and bar timing, feature definitions, regime classification, entry/exit/invalidation, order intent, SL/TP, position sizing contract, conflict resolution, missing-data behavior, costs, fixtures and acceptance criteria.

Strategies emit intent only. Central risk and execution modules approve or reject orders. Position management modules must be separately switchable and tested. All features use information available at decision time. No trading rules become production defaults before OOS and demo validation.
