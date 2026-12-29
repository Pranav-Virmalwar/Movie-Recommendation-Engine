# Evaluation and deployment notes

## Offline experiment

The MovieLens 100K ratings are sorted by timestamp. A global 70% / 15% / 15% chronological split gives 69,997 training, 15,003 validation and 15,000 test interactions; timestamps tied at a boundary go into the later partition. Rating 4 or 5 is a positive. Evaluation targets are unique positive items in the holdout that were not previously rated by that user. Scores are macro-averaged over test users with at least one target. Recall divides hits by all target items, including cold items absent from the training catalog; NDCG uses binary relevance and ideal DCG at 10. Coverage is the number of distinct recommended items divided by all items observed in the training catalog.

Five popularity weights were compared on validation NDCG@10; 0.25 won. Both systems were then fit on training plus validation and evaluated once on the test period. The test contains 212 eligible users, of whom 135 have no training history. There are 8,471 positive targets, including 59 cold-item targets the prototype cannot recommend.

| Test metric | Most popular | Two-stage |
| --- | ---: | ---: |
| Recall@10 | 0.0850 | 0.0716 |
| NDCG@10 | 0.2667 | 0.2676 |
| Catalog coverage | 4.67% | 7.86% |

The two-stage system has a small NDCG advantage and a larger coverage advantage, but worse recall. These are observational offline results on old, explicit movie ratings, not estimates of clicks, purchases, user satisfaction or statistical significance. Popularity is counted from positive training ratings, and the baseline excludes already-rated movies just like the model. Sparse histories and the high cold-user share strongly affect this split; results could change with different periods, candidate sets or thresholds.

## API measurement

The local `ThreadingHTTPServer` was benchmarked on loopback with Python 3.14.6 on an Apple M5 Pro MacBook Pro, macOS 26.5.1. After 20 warm-up requests, 500 sequential HTTP requests cycling through distinct test-period users gave client-side p50 **0.236 ms**, p95 **0.649 ms**, and p99 **0.765 ms**. The 500 included 298 cold-user requests. Measurements include HTTP, ranking, serialization and response on the same machine, but exclude model startup, network hops, deployment infrastructure and concurrent load. See [raw latency results](../results/latency.json); do not treat these values as a production SLA.

## Proposed A/B test

Randomize eligible signed-in users consistently by user ID between the current popularity policy and the two-stage policy. Log assignment, eligible candidate set, actual displayed items, position, request timestamp, model version and outcomes, subject to privacy and consent requirements. Keep exposure and UI identical. Pre-register the primary metric (for example, per-user recommendation click-through over a fixed window), secondary engagement and catalog-diversity metrics, and guardrails for latency, errors and negative feedback. Define a minimum detectable effect and calculate sample size and duration from baseline variance before launch; account for repeated users and run a sample-ratio mismatch check. Analyze by assigned group (intent-to-treat), include confidence intervals and monitor guardrails throughout. Avoid interpreting offline gains as online impact. Roll back on pre-specified error or latency thresholds; investigate cold-start cohorts separately without treating unplanned slices as conclusive.
