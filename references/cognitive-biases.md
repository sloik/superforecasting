# Bias Watchlist + Debiasing Moves

Run this as a pre-mortem before committing a probability. For each, the tell and the fix.

| Bias | Tell in a forecast | Debiasing move |
|------|--------------------|----------------|
| **Anchoring on the inside view** | You jumped straight to the vivid story of *this* case | Look for a comparable reference class before adjusting. Label any judgmental prior. |
| **Base-rate neglect** | No reference class was ever named | State eligible and YES counts or explain why comparable counts are missing. |
| **Availability** | Recent/dramatic events dominate the estimate | Ask "what's the long-run frequency?", not "what comes to mind?" |
| **Confirmation** | You only gathered evidence for your view | State the strongest opposing argument and explain its weight. |
| **Overconfidence** | Probabilities cluster near 0/1; ranges too tight | Test plausible assumptions and inspect calibration over comparable resolved forecasts. |
| **Scope insensitivity** | Same number regardless of magnitude/time horizon | Re-derive for the precise threshold and observation window. |
| **Wishful thinking / motivated reasoning** | The forecast is what you *want* | Ask "would I bet on this at these odds against a sharp opponent?" |
| **Narrative/hedgehog lock-in** | One Big Theory explains everything | Fox it: list multiple clashing causal forces |
| **Over-reaction to news** | Big swing on a single headline | Ask how diagnostic the news is and whether earlier evidence already captured it. |
| **Under-reaction / anchoring to prior forecast** | Ignoring genuine new signal to stay consistent | Pre-commit update triggers (step 7) so real signal moves you |
| **Conjunction fallacy** | A detailed scenario feels *more* likely than its parts | Check that P(A∧B) ≤ P(A), and use P(A) × P(B given A). |
| **Hindsight (at resolution)** | "I basically knew it" post-hoc | Score honestly with `brier.py`; luck ≠ skill on a single case |
| **Ensemble groupthink** | All agents agree because they share priors/training | Collect estimates separately, identify shared evidence and check any extremizing factor against held-out results. |

## Pre-mortem prompt (say this before finalizing)
> "Assume this forecast turns out badly wrong. What's the most likely reason? Which of the
> biases above is most in play here?" — then adjust the probability and/or widen the interval.
