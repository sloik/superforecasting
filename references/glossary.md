# Forecasting glossary

Use these terms in questions, rationales, and score reports. CLI names and stored fields appear in code formatting.

| Term | Meaning |
| --- | --- |
| **Forecast question** | A statement of observable outcomes and the rule that determines which occurred. A binary question resolves YES (`1`) or NO (`0`). |
| **Resolution criteria** | The outcome rule, observation cutoff, resolution source and rules for missing or ambiguous evidence. For an ordered distribution, include all bin boundaries and their inclusivity. |
| **Observation cutoff** | The last time at which a qualifying event can occur, or the end of the measurement window. Include the time zone when material. |
| **Resolution source** | The authority or data used to apply the criteria. Specify fallback sources and precedence where needed. |
| **Expected resolution date** | When the answer is expected to be knowable. The ledger uses `--resolve-by` for review scheduling. It may be later than the observation cutoff. |
| **Forecast lock** | The deadline for issuing or revising an estimate. Stop revising when the outcome becomes known, even if the entry remains open. The ledger leaves enforcement of the lock to the forecaster. |
| **Resolution (ledger)** | Recording an observed outcome under the original criteria. Open and superseded entries are excluded from scoring. |
| **Void / superseded forecast** | A question whose rules no longer permit scoring or which has been withdrawn. `supersede` preserves the history and can reference a replacement ID. |
| **Reference class** | A set of comparable past cases with a defined selection rule and comparable observation windows. |
| **Base rate** | An observed proportion for a defined reference class, with an explicit numerator and denominator. Smoothing a base rate can supply an estimate for a prior. |
| **Outside view / inside view** | Start with comparable cases or an explicit proxy for the outside view. Use evidence specific to the target case for the inside view. |
| **Prior / posterior** | Probability before and after the evidence in a specified update. A previous posterior can be the prior for the next update. |
| **Likelihood ratio (LR)** | How much more likely the observed evidence would be under YES than under NO, using the same conditioning information on both sides. An LR above one raises the odds of YES. |
| **Forecast probability** | An estimate from zero to one for a stated event. A binary forecast records the YES probability as `prob`. Calibration is estimated from a collection of outcomes. |
| **Ordered outcome bins** | Mutually exclusive and collectively exhaustive intervals in increasing order for a numeric outcome. `--bins` declares labels and `--dist` supplies their probabilities, summing to one. |
| **Quantile** | A value at a specified cumulative probability of a distribution. For example, p50 is the median. Quantiles and probabilities assigned to outcome bins describe the distribution in different ways. |
| **Probability history** | The initial binary probability and later revisions in order (`prob_history`). An update trigger is evidence or a milestone that prompts review. |
| **Forecaster / ensemble / pool** | A forecaster is the person, model, or named ensemble responsible for a forecast. An ensemble supplies several estimates. A pool is the resulting mathematical combination. |
| **Extremizing** | Moving a pooled probability farther from 0.5 by expanding its log odds. The tool uses a factor of one by default. |
| **Calibration / reliability** | Agreement between forecast probabilities and observed frequencies over many comparable cases. The reliability term measures squared calibration error for the probability groups used by `brier.py`. |
| **Resolution (score component)** | How much observed event frequencies differ among probability groups. Greater resolution means better discrimination among question groups. |
| **Calibration bin** | A group of similar issued YES probabilities for a reliability table. An ordered outcome bin groups possible realized values instead. |
| **Brier score / Ranked Probability Score (RPS)** | Binary Brier is squared error `(p − outcome)²`. RPS sums squared errors at ordered cumulative outcome boundaries. Lower is better for both. The toolkit reports them separately. |
| **Baseline / Brier Skill Score (BSS)** | A comparison forecast and the relative improvement `1 − forecast Brier / baseline Brier`, using identical cases. The skill score is undefined for a perfect baseline. |

See the [playbook](../SKILL.md) and [aggregation and scoring](aggregation-and-scoring.md) for how to use these terms.
