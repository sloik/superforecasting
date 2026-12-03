# Question typing and triage

Match effort to the question. A stable mechanism may support a quick calculation. A distant or reflexive event may warrant scenarios, a broad sensitivity range, or a more tractable subquestion. See the [glossary](glossary.md) for the resolution terms below.

| Shape | Example | Handling |
| --- | --- | --- |
| Binary | Will a contract be signed by year-end? | Estimate the YES probability, record `--prob`, resolve YES/NO and score using binary Brier. |
| Numeric threshold | Will the count exceed 10? | This is binary. If a quantity model helps, use `montecarlo.py` and match its comparison operator to the resolution criterion. |
| Ordered distribution | How many units will ship in 2027? | Declare increasing, mutually exclusive and exhaustive outcome bins with explicit boundaries. Log their probabilities with `--bins` and `--dist`, resolve with `--outcome-bin` and score using RPS. |
| Unordered categories | Which of four suppliers will win, if any? | Ensure the categories partition the outcomes and probabilities sum to one. The ledger currently supports binary forecasts and ordered distributions. Keep a separate record for an unordered categorical forecast. |
| Conditional | If the contract is signed this year, will delivery occur by June? | Define when the condition and target are observed. Estimate the probability of delivery given signing. Specify void treatment if the condition fails. A joint forecast `P(signed and delivery)` answers a different question. |
| Decision | Should we sign the contract? | Forecast material outcomes under each feasible option. Use costs, benefits and risk tolerance to decide how those probabilities affect the choice. |

## Resolution criteria

1. Define the observation window, unit, threshold or bin boundaries, and which edge cases qualify.
2. Name the resolution source, applicable edition or release, and any fallback source.
3. Set the observation cutoff, forecast lock and expected resolution date. Include a time zone where material. A later source release can confirm an event within an earlier observation window.
4. Agree how delayed data, revisions, cancellations and ambiguous cases will be handled. Apply that rule when resolving or superseding the forecast.

The ledger stores labels for ordered outcome bins and uses the order in scoring. The forecaster writes down the numeric boundaries and resolves the realized value to its declared label.
