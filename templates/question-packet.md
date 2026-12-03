# Question packet — <short title>

Give every responder the same wording and information date. Collect their first estimates separately, before revealing other answers. Record overlaps in evidence when compiling with the [ensemble sheet](ensemble-compile.md). See the [glossary](../references/glossary.md).

## Question and resolution criteria

- Exact question and YES/NO rules or ordered outcome bins, including the boundaries
- Observation cutoff, forecast lock and time zone
- Resolution source and expected resolution date
- Rules for ambiguous evidence, missing data or withdrawals

## Shared background

- Information date and time
- Verified facts and primary sources
- Material uncertainties in the evidence

## Response to collect

```text
FORECASTER ID: <person/model/ensemble>
BASE RATE: <reference class, eligible count, YES count, or no comparable count>
PRIOR: <chosen probability and reason>
KEY DRIVERS: <arguments in both directions and sources or assumptions>
FINAL PROBABILITY: <binary YES probability, or probability for each declared bin>
WHY RIGHT: <evidence supporting the estimate>
WHY WRONG: <concrete assumptions that could fail and in which direction>
UPDATE TRIGGERS: <signals, direction and review cadence>
```

Binary forecasts can be pooled with `python3 scripts/aggregate.py P1 P2 P3`. Compare the estimates and their assumptions before selecting the pool. For ordered distributions, align the bins before comparing the probability vectors. Report any quantiles separately.
