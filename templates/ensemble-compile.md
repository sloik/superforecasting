# Ensemble compile sheet — <question title>

Use after collecting separate responses to one [question packet](question-packet.md). See the [glossary](../references/glossary.md) for aggregation terms.

| Forecaster ID | Prior and reference class | Forecast | Material evidence | Main uncertainty |
| --- | --- | --- | --- | --- |
| | | | | |

## Pool and disagreement

- Confirm that every estimate uses the same outcome, observation cutoff and information date.
- Compare the simple mean and geometric mean of odds for binary forecasts. Run `python3 scripts/aggregate.py P1 P2 P3` for the latter.
- Compare rationales and note overlap in data, models and assumptions. Explain which differences matter for the outcome.
- Record any weighting and its rationale. If using an extremizing factor, record the comparable held-out results that support the choice.

## Forecast record

- Pooled estimate, forecaster ID, method and forecast timestamp
- **Why right** and **Why wrong**
- Update triggers and review date
