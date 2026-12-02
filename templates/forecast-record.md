# Forecast record — <question title>

Use the [glossary](../references/glossary.md) for question and scoring terms.

## 1. Triage

- Exact question and YES/NO rules or ordered outcome bins
- Observation cutoff, forecast lock and time zone
- Resolution source and expected resolution date
- Rules for delayed, missing or ambiguous evidence

## 2. Decompose

- Drivers, conditional branches and dependencies
- Observable quantities and assumptions

## 3. Outside view

- Reference class, inclusion rule, observation window and sources
- YES and eligible counts, base rate and sampling interval, if available
- Chosen prior or labeled proxy and sensitivity to other defensible choices

## 4. Inside view

| Evidence and source | Direction | Conditional LR or judgment | Dependence and limitations |
| --- | --- | --- | --- |
| | | | |

## 5. Weigh perspectives

- Alternative explanation or independently elicited estimates
- Shared evidence, disagreement, pooling method and assumptions

## 6. Quantify

- Forecaster ID and forecast timestamp
- Final YES probability or a vector aligned with the declared ordered outcome bins
- **Why right** — evidence supporting the estimate
- **Why wrong** — concrete assumptions that could fail and in which direction
- Sensitivity and rationale-quality check

## 7. Plan updates

- Evidence that would raise or lower the probability and by roughly how much
- Review date or cadence

## 8. Record and score

Record the expected resolution date with `--resolve-by`. Include the observation cutoff, resolution source, criteria and supporting evidence in the question or rationale.

- Binary entry uses `forecastlog.py add --question "..." --prob P --forecaster ID --resolve-by YYYY-MM-DD`, then `resolve --id N --outcome O` with outcome 0 or 1.
- Ordered distribution entry uses `forecastlog.py add --question "..." --bins "low,mid,high" --dist "0.2,0.5,0.3" --forecaster ID --resolve-by YYYY-MM-DD`, then `resolve --id N --outcome-bin mid` if the observed value is in `mid`.
- Fill in the verified outcome and source, date resolved, score, and one lesson. If void, record the reason and supersede the forecast.
