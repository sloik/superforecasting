# Aggregation & Scoring — the math the assistant runs

## 1. Combining forecasts (the ensemble / crowd step)

You have several probabilities p₁…pₙ for the same YES/NO question (from different agents,
models, or people) with the same resolution criteria and information date. See the [glossary](glossary.md).

### Toolkit default: geometric mean of odds

Convert each probability to odds, take the geometric mean, then convert back:

    oᵢ = pᵢ / (1 − pᵢ)
    o_pool = (o₁ · o₂ · … · oₙ)^(1/n)
    p_pool = o_pool / (1 + o_pool)

Equivalently, take the inverse-logit of the mean log odds. For the mathematical
pool with fixed normalized weights, applying the same likelihood ratio to each
forecast commutes with pooling. This property is called external Bayesianity.
The tool clips inputs to `[1e-6, 1 - 1e-6]` before taking logs, so the identity
applies when neither order activates clipping. Compare with a simple probability
mean when forecasts differ sharply or include near-certain estimates.

### Optional extremizing

The factor `a` scales the pooled log odds:

    logit(p_ext) = a · logit(p_pool)

The default `a = 1` leaves the pool as computed. The value of extremizing
depends on information overlap and the pool used. Use a larger factor only when
comparable held-out forecasts support it and the inputs bring distinct
information. Separate prompts can reduce anchoring between responders. Check
whether they still rely on the same evidence, models or assumptions.

Tool: `scripts/aggregate.py 0.6 0.7 0.55 0.8 [--extremize 2.0] [--p .. --w ..]`

### Track-record weights
When forecasters have comparable scored histories, the tool can weight them by smoothed historical Brier. Check question mix, horizon and forecast timing before using these weights:

    python3 scripts/aggregate.py \
      --p 0.60 --forecaster alice \
      --p 0.70 --forecaster bob \
      --track-log /path/to/scored-forecasts.jsonl

The tool uses a conservative prior (`prior_brier=0.25`, `prior_n=5`) so one lucky forecast
does not dominate. Missing track records default to weight 1. Treat these weights as a nudge,
not a substitute for inspecting rationales.

### Time decay
Older forecasts can become stale as resolution approaches. Apply exponential decay when you
are pooling forecasts made at different times:

    python3 scripts/aggregate.py \
      --p 0.60 --date 2026-07-01 \
      --p 0.70 --date 2026-07-12 \
      --half-life-days 14 --as-of 2026-07-14

Use time decay when the information environment changes quickly. Do not use it to erase a
still-valid older rationale just because it is older.

## 2. Bayesian updating (the inside-view step)

With earlier evidence `E_<i` in the conditioning set for each update:

    posterior_odds = prior_odds · LR₁ · LR₂ · …
    LRᵢ = P(Eᵢ | YES, E_<i) / P(Eᵢ | NO, E_<i)

Use unconditional ratios for several signals only when the signals are
conditionally independent under both YES and NO. Multiple reports of the same
event usually warrant a single update. An LR above one raises the odds of YES,
below one lowers them, and one leaves them unchanged. If plausible ratios vary
widely, run sensitivity checks and report the assumptions.

Tool: `scripts/bayes.py --prior 0.3 --lr 3.0 --lr 0.7` (or `--pe-h/--pe-nh`).

## 3. Scoring yourself — the Brier score

    Brier = mean( (p − outcome)² )        outcome ∈ {0,1}

- 0.00 = perfect. 0.25 = the score of always guessing 0.5. Lower is better.
- (For 2-outcome events using the {0,1} convention above; note some texts use a ×2 convention
  that puts the "coin flip" at 0.50 — this project uses the (p−o)² convention, coin flip 0.25.)

### Murphy decomposition (with K probability bins)
    Binned Brier = Reliability − Resolution + Uncertainty

    Reliability = (1/N) Σ_k n_k (p̄_k − ō_k)²     ← calibration error (want LOW)
    Resolution  = (1/N) Σ_k n_k (ō_k − ō)²        ← discrimination (want HIGH)
    Uncertainty = ō (1 − ō)                        ← difficulty of the event mix (fixed)

where within bin k there are n_k forecasts with mean forecast p̄_k and observed frequency ō_k,
and ō is the overall observed frequency in the scored sample.

- **Reliability / calibration**: do your 70% forecasts come true ~70% of the time?
- **Resolution / discrimination**: do you dare to move away from the base rate, correctly?
- You improve by lowering reliability error and raising resolution. Uncertainty you can't change.

The three terms reproduce the score obtained after replacing each forecast with
its bin mean. They also reproduce the raw score when each occupied bin contains a
single issued probability. `scripts/brier.py` prints the raw Brier score and the
binned decomposition separately. The table flags large differences between
mean YES probability and observed YES frequency. Read those differences with the
bin counts. Use `--forecaster ID` to inspect one forecaster's record.

### Opt-in time-weighted (trajectory) Brier

When a forecast has belief updates, inspect how long each probability was live as well as its
latest value:

    python3 scripts/brier.py --time-weighted

For each resolved forecast, `prob_history` is treated as a right-continuous step function: a
probability holds from its timestamp to the next update, and the final probability holds to the
resolution timestamp. Its trajectory score is the duration-weighted mean of segment errors:

    TWB = Σ days_liveᵢ · (pᵢ − outcome)² / Σ days_liveᵢ

The aggregate is the mean of those per-forecast scores, so each forecast has equal weight. A
zero or out-of-order interval contributes zero duration. If a trajectory has no updates, lacks a
usable timestamp, or has zero total duration, it degrades to that forecast's standard latest-
probability Brier. This is additive and opt-in: default Brier output, including the `(p−o)²`
convention and its 0.25 coin-flip score, remains unchanged.

The ledger does not enforce a forecast lock. Stop revisions once forecasting closes or the
outcome becomes known, whichever is earlier. The tool uses the recorded resolution timestamp
as the final time-weighted boundary, which can differ from a tournament's scoring cutoff.

### Ordered-bin distributions: Ranked Probability Score (RPS)

For a numeric or range question discretized into ordered bins, log a coherent distribution:

    python3 scripts/forecastlog.py add --question "2027 units?" \
      --bins "under-10,10-20,over-20" --dist "0.2,0.5,0.3" --resolve-by 2027-12-31
    python3 scripts/forecastlog.py resolve --id 7 --outcome-bin 10-20

The distribution has K ordered bins and probabilities p₁…p_K that sum to 1. If the realized
bin is m, let P_k and O_k be the forecast and realized cumulative probabilities through k.
The stored, un-normalized score is:

    RPS = Σ_(k=1)^(K−1) (P_k − O_k)²

Lower is better; zero is a point mass on the realized bin. RPS is strictly proper for ordered
categorical outcomes (Epstein 1969; Murphy 1969/1970) and is the discrete analog of CRPS. It
credits near misses, which is appropriate for a numeric scale. With two bins `[NO, YES]`, it
reduces exactly to this project's `(p−o)²` Brier convention. Compare raw RPS on the
same question and bin scheme. RPS here sums across `K−1` thresholds, so different
bin schemes can change the score scale.

### Brier Skill Score (baseline comparison)
Raw Brier is hard to interpret without a baseline. Compare against a constant prior, base rate,
crowd probability, or local median:

    python3 scripts/brier.py --baseline-prob 0.5
    python3 scripts/brier.py --baseline-field crowd_prob

    BSS = 1 - (Brier / baseline_Brier)

Positive BSS means the forecast beat the baseline. Negative BSS means the
baseline did better. A perfect baseline makes the ratio undefined. The field
comparison uses only rows with the baseline field for both scores. Use baselines
available at comparable forecast times. The automatic comparison with observed
sample frequency is retrospective because it uses the eventual outcomes.

Sources: [Murphy (1973)](https://doi.org/10.1175/1520-0450%281973%29012%3C0595%3AANVPOT%3E2.0.CO%3B2), [Stephenson et al. (2008)](https://doi.org/10.1175/2007WAF2006116.1), [Murphy (1974)](https://doi.org/10.1175/1520-0493%281974%29102%3C0048%3AASSSFP%3E2.0.CO%3B2). See the [method audit](method-evidence.md) for forecast aggregation and the tournament studies.
