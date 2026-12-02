# Per-question checklist

Use the [playbook](../SKILL.md) to choose operator, copilot or coach mode. Use the [glossary](glossary.md) for question and scoring terms.

## 1. Triage

- [ ] Define the observable outcomes, observation cutoff, forecast lock, resolution source and expected resolution date.
- [ ] Specify units, thresholds and inclusive boundaries. Define what voids the question or delays resolution.
- [ ] Match effort to tractability and stakes. For a decision, identify the estimate that could change the choice.

## 2. Decompose

- [ ] Separate measurable drivers from assumptions. Include a residual scenario if needed for exhaustive coverage.
- [ ] Check dependencies. Use conditional estimates for sequential paths. If simulating, model shared drivers explicitly or compare scenarios.

## 3. Outside view

- [ ] Record the inclusion rule, comparable observation window, source and eligible counts before adjusting for the target case.
- [ ] Compute a measured base rate with `baserate.py`. Explain the prior chosen and any difference between it and the raw frequency.
- [ ] Check comparable classes, missing outcomes and sample limitations. Where comparable counts are unavailable, label any proxy or judgmental prior and test sensitivity.

## 4. Inside view

- [ ] Verify material facts with primary evidence. Cross-check important, contested or ambiguous inputs when independent evidence exists.
- [ ] Weigh the strongest causal argument in each direction and check what the prior already reflects.
- [ ] Run `bayes.py` for supported likelihood ratios. Group duplicate signals or condition on earlier signals. Label judgmental revisions and test their sensitivity.

## 5. Weigh perspectives

- [ ] Check an alternative explanation or collect forecasts separately against the same resolution criteria and information date.
- [ ] Investigate disagreement and shared evidence. Record how the estimates were pooled if an ensemble was used.

## 6. Quantify

- [ ] Check precision and coherence. Probabilities for exhaustive outcomes sum to one. Nested threshold probabilities follow the threshold ordering.
- [ ] Run the [rationale checklist](rationale-quality.md). Write **Why right** and **Why wrong** bullets with concrete evidence and failure modes.
- [ ] Attribute the estimate to its actual forecaster. In copilot mode, let the user commit before revealing the agent's estimate.

## 7. Plan updates

- [ ] Record signals in each direction, their plausible impact and a review date or cadence.
- [ ] Append binary revisions with `forecastlog.py update --id N --prob X --note "<evidence>"` before the forecast lock and before the outcome becomes known.

## 8. Record and score

- [ ] Log each committed, supported forecast with original criteria and `--resolve-by`. Include the cutoff and resolution source in the rationale or question.
- [ ] Resolve using the original criteria. Supersede void forecasts and record the reason.
- [ ] Score resolved forecasts with `brier.py`. Compare matched questions at comparable forecast times and inspect calibration across a meaningful sample. Record one lesson from the outcome and the forecast process.
