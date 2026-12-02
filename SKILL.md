---
name: superforecasting
description: >-
  Use for probability questions, forecasts with a deadline, and consequential
  decisions. Frame a resolvable question, decompose it, look for a reference class,
  weigh and verify evidence, quantify uncertainty, and record and score forecasts
  when the outcomes are observable. Works with Markdown and Python 3.
license: MIT
metadata:
  version: "1.1.0"
  author: Lukasz Stocki
---

# Superforecasting Playbook

Produce a testable forecast with enough evidence and assumptions for someone else to challenge it. Measure calibration across resolved forecasts over time. The [glossary](references/glossary.md) defines the terms used here, in the templates, and in the scoring tools.

## Choose the mode

- **Operator.** The agent researches and makes the forecast. Record the agent's forecaster ID.
- **Copilot.** Default for a user's own tournament entry. Elicit the user's initial estimate before showing the agent's estimate. Bring verified facts, reference classes, and serious counterarguments. The user selects the assumptions and commits their final estimate before seeing the agent's. Label each estimate by its actual author and score separately with `python3 scripts/brier.py --forecaster <id>`. A copilot that has already seen the user's estimate can critique it. Use a responder who has not seen that estimate for a separately elicited forecast.
- **Coach.** On request, the user researches and forecasts while the agent asks questions. Attribute the forecast to the user.

For decisions, forecast material outcomes under each feasible option, then separately discuss costs, benefits and the threshold at which the choice changes. Use scenarios or a decision threshold when a scorable forecast cannot be formulated. See [question typing](references/question-typing.md) for supported formats.

## Run the eight steps

1. **Triage.** Write exactly what resolves YES or NO, or define the ordered outcome bins. Specify the observation cutoff, forecast lock, resolution source, expected resolution date, and what happens if evidence is delayed or inconclusive. Use a time zone when it can affect the outcome. Keep tournament wording fixed and look up its void rules. Scale effort to tractability and stakes.
2. **Decompose.** Break the event into measurable drivers. For alternative scenarios, make them mutually exclusive and exhaustive and weight each conditional probability by its scenario probability. For sequential conditions, multiply conditional probabilities. When modeling a quantity, `scripts/montecarlo.py` samples each named input independently. Represent shared drivers explicitly or run scenarios and sensitivity checks when inputs move together. Report threshold probabilities and quantiles as results under those assumptions.
3. **Take the outside view.** Before detailed case-specific adjustment, specify the population, eligibility, comparable observation window, and the denominator. Check selection, incomplete follow-up and changes in the underlying process. Compute a measured base rate as YES cases divided by eligible cases using `scripts/baserate.py --hits k --total n`. Report the counts, chosen prior and sensitivity to other defensible classes. The Wilson interval describes sampling uncertainty in the reference-class proportion under its assumptions. If no comparable count is available, say so and identify any proxy or judgmental prior and how the result changes across plausible priors.
4. **Take the inside view.** Verify material empirical claims against primary records or data and cross-check important, disputed or ambiguous claims when independent evidence exists. Note single-source limitations and distinguish observed facts from estimates. Weigh the strongest causal forces in each direction and check what the prior already reflects. Use `scripts/bayes.py` when credible likelihood ratios can be estimated. For related signals use conditional likelihood ratios, one joint update, or alternative scenarios. Label approximate ratios as judgments and test sensitivity. When the evidence does not support a ratio, explain the direction and size of the judgmental revision directly.
5. **Weigh perspectives.** Try a credible alternative explanation or ask responders to return estimates before seeing each other's answers. Use the same [question packet](templates/question-packet.md), cutoff and information date. Investigate disagreement and shared evidence. Personas and model runs can expose different assumptions even when they rely on common information. For multiple binary estimates, `scripts/aggregate.py` defaults to a mean of log odds. A simple mean is a useful comparison. Leave extremizing off unless comparable held-out results support it and the inputs bring distinct information.
6. **Quantify.** Commit a probability for a binary event or a coherent distribution across predeclared ordered outcome bins. Check complements, nested thresholds, conditional branches and the sensitivity of the number to material assumptions. Choose precision the evidence supports. Use [the rationale checklist](references/rationale-quality.md), and provide **Why right** and **Why wrong** bullets with evidence and concrete failure modes. If the task lacks criteria that let you commit a forecast, describe the evidence or wording that would make it scorable.
7. **Plan updates.** Record the expected signal, direction, approximate impact when defensible, and when to review. Revise on material evidence up to the forecast lock or until the outcome becomes known, whichever comes first. Use `scripts/forecastlog.py update --id N --prob X --note "<evidence>"` for a binary forecast. The ledger appends the revision under the same ID. Ordered distribution revisions are currently unsupported by `update`.
8. **Record and score.** Log each real forecast when committed with its estimate, rationale, original criteria and expected resolution date (`--resolve-by`). Use `forecastlog.py list --overdue` or `list --due N` when reviewing deadlines. Resolve against the original criteria and document the outcome source in the forecast record. If the question is void, use `forecastlog.py supersede --id N --reason "..."`. Score resolved binary forecasts with `brier.py` and ordered distributions with RPS via the same tool. Use matched questions and comparable forecast times for baseline or crowd comparisons. Review calibration over a meaningful sample and capture a lesson at resolution.

Use the [per-question checklist](references/workflow.md) during a forecast and the [forecast record](templates/forecast-record.md) to record the result. For multi-agent work, use the [ensemble compile sheet](templates/ensemble-compile.md). Do not use a forecast or its score as evidence for unrelated questions without checking comparability.

## Tools

| Task | Command or reference |
| --- | --- |
| Measure the reference-class proportion | `scripts/baserate.py --hits k --total n` |
| Apply a supported likelihood ratio | `scripts/bayes.py --prior P --lr LR` |
| Simulate a decomposed quantity | `scripts/montecarlo.py --spec model.json` |
| Pool binary forecasts | `scripts/aggregate.py P1 P2 P3` |
| Record a forecast | `scripts/forecastlog.py add --question "..." --prob P --resolve-by YYYY-MM-DD` |
| Record an ordered distribution | `scripts/forecastlog.py add --question "..." --bins "low,mid,high" --dist "0.2,0.5,0.3"` |
| Resolve and score | `scripts/forecastlog.py resolve` then `scripts/brier.py` |
| Inspect one forecaster or score a binary probability history | `scripts/brier.py --forecaster ID` or `scripts/brier.py --time-weighted` |
| Compare against a baseline | `scripts/brier.py --baseline-prob P` or `scripts/brier.py --baseline-field crowd_prob` |

Run the scripts with `python3`. Use `--help` to see inputs. The ledger path is `--log`, then `$FORECAST_LOG`, then `~/.superforecasting/forecasts.jsonl`. The default binary score uses the latest probability at resolution. The forecaster enforces the forecast lock because the ledger permits updates on open binary entries until they are resolved or superseded. The optional time-weighted score covers the recorded trajectory and may differ from a tournament's rules. See [aggregation and scoring](references/aggregation-and-scoring.md) for formulas and conventions.

## Method and evidence

The eight-step pipeline is this toolkit's implementation of principles in Tetlock and Gardner's *Superforecasting*. Good Judgment Project studies found benefits from training, teamwork and tracking in their geopolitical tournament. They also examined characteristics of high-performing forecasters. Performance on a particular forecasting task still needs its own evaluation. See [the method audit](references/method-evidence.md), [the book summary](references/ten-commandments.md), and the [bias checklist](references/cognitive-biases.md).
