# Superforecasting — a cross-harness forecasting playbook + toolkit

[![tests](https://github.com/sloik/superforecasting/actions/workflows/tests.yml/badge.svg)](https://github.com/sloik/superforecasting/actions/workflows/tests.yml)

Use this playbook and six dependency-free Python scripts to frame testable forecasts,
verify evidence and measure calibration after outcomes are known. Any agent that can
read Markdown and run `python3` can use the skill.

Start with the [playbook](SKILL.md), look up terms in the [glossary](references/glossary.md),
and see [the method audit](references/method-evidence.md) for the evidence and its limits.

## What's inside

```
Superforecasting/
├── SKILL.md                     ← the playbook (start here; every harness loads this)
├── references/
│   ├── ten-commandments.md      Tetlock's 10 commandments, expanded
│   ├── glossary.md              forecasting and scoring terms
│   ├── method-evidence.md       research behind the playbook
│   ├── workflow.md              per-question checklist
│   ├── aggregation-and-scoring.md   the math: geo-mean of odds, extremizing, Brier
│   ├── rationale-quality.md     checklist for judging the written rationale
│   ├── cognitive-biases.md      bias watchlist + debiasing moves
│   └── question-typing.md       triage: clocklike vs cloudlike, question shapes
├── templates/
│   ├── question-packet.md       portable packet to run across agents
│   ├── forecast-record.md       single-forecast writeup
│   └── ensemble-compile.md      combine multiple agents' answers
├── scripts/                     stdlib-only Python 3, run with --help
│   ├── baserate.py              outside view: reference class → base rate + interval
│   ├── bayes.py                 inside view: Bayesian odds update
│   ├── montecarlo.py            Fermi-ized simulation of range-valued quantities
│   ├── aggregate.py             pool many forecasts (geo-mean of odds + extremizing)
│   ├── brier.py                 Brier score + calibration/resolution decomposition
│   └── forecastlog.py           record → resolve → score forecasts (JSONL ledger)
├── tests/                       stdlib unittest suite and lifecycle conformance
├── formal/                      TLA+ lifecycle model, configurations and operations guide
├── tools/                       hook installer, TLC campaign and Oracle admission guard
└── .github/workflows/           hosted Python matrix and maintained-main Oracle verification
```

Your calibration ledger is **not** stored in this folder — see
[Where your forecasts are stored](#where-your-forecasts-are-stored).

## The workflow in one line
**Triage → decompose → outside view → inside view → weigh perspectives → quantify → plan updates → record and score.**

See `SKILL.md` for the full pipeline and `references/workflow.md` for the paste-in checklist.

## Install

There is nothing to build and nothing to install — clone it and it works.

```bash
git clone https://github.com/sloik/superforecasting.git
cd superforecasting
python3 -m unittest discover -s tests     # optional sanity check; stdlib only
```

**Claude (Claude Code / Cowork)** — symlink the checkout into your skills directory so it is
auto-discovered:

```bash
mkdir -p ~/.claude/skills
ln -s "$PWD" ~/.claude/skills/superforecasting
```

**Any other agent (Codex, Aider, …)** — point it at `SKILL.md` and let it call the scripts;
they are plain CLIs with `--help`:

```bash
python3 scripts/baserate.py --hits 3 --total 11
```

## Quick start

Run this example from the repository root. It uses synthetic forecasts and a temporary ledger.

```bash
(
cd scripts || exit 1
example_dir=$(mktemp -d) || exit 1
trap 'rm -f -- "$example_dir/forecasts.jsonl"; rmdir -- "$example_dir"' EXIT
export FORECAST_LOG="$example_dir/forecasts.jsonl"

# Outside view: 3 of 11 comparable cases resolved YES
python3 baserate.py --hits 3 --total 11

# Inside view: update a chosen prior with two conditional likelihood ratios
python3 bayes.py --prior 0.31 --lr 2.0 --lr 0.8

# Fermi-ized numeric question via Monte Carlo
python3 montecarlo.py --json '{"trials":50000,"vars":{"x":{"dist":"triangular","lo":10,"mode":20,"hi":40}},"expr":"x","threshold":25,"direction":">"}'

# Ensemble: pool four agents' probabilities
python3 aggregate.py 0.6 0.7 0.55 0.8

# Compare two forecasts at a fixed information date
python3 aggregate.py --p 0.6 --date 2026-07-01 --p 0.7 --date 2026-07-12 --half-life-days 14 --as-of 2026-07-14

# Try the binary lifecycle with its own question and rationale
python3 forecastlog.py add --question "Will version 2 appear on the release page by 2026-12-31 UTC?" --prob 0.35 --resolve-by 2027-01-01 --forecaster demo --rationale "Use the official release page. Count the final version 2 release only."
python3 forecastlog.py update --id 1 --prob 0.45 --note "release candidate published"
python3 forecastlog.py list --overdue
python3 forecastlog.py list --due 14
python3 forecastlog.py resolve --id 1 --outcome 0
# Compare the final forecast with a constant benchmark fixed for the whole example
python3 brier.py --forecaster demo --baseline-prob 0.30
# Optional: also score how long each belief was held before resolution
python3 brier.py --time-weighted

# Log an ordered numeric/range distribution; it is RPS-scored separately from binary Brier
python3 forecastlog.py add --question "2027 units?" --bins "under-10,10-20,over-20" --dist "0.2,0.5,0.3" --resolve-by 2027-12-31
python3 forecastlog.py resolve --id 2 --outcome-bin 10-20
python3 brier.py
)
```

For a withdrawn or void question, record its reason with `forecastlog.py supersede --id N --reason "..."`.
To weight forecasts by comparable scored histories, see [track-record weights](references/aggregation-and-scoring.md#track-record-weights).

The forecasting toolkit and Python tests require **Python 3.8+** (standard library — no pip installs).
TLA+ verification uses the shared **Oracle queue** and its pinned JDK/TLC toolchain;
local callers need the `tla-queue` client, with no local Java/TLC fallback.
See [the formal verification guide](formal/README.md) for submission and evidence retrieval.

## Where your forecasts are stored

The ledger lives **outside** this folder, so the skill never writes into its own checkout —
it keeps working when installed read-only or symlinked, and one setting points every harness
on the machine at the same record. Resolution order, highest priority first:

1. `--log <path>` on `forecastlog.py` or `brier.py`
2. `$FORECAST_LOG`
3. `~/.superforecasting/forecasts.jsonl` (created on first write)

```bash
# recommended: pick a durable location once, in your shell profile
export FORECAST_LOG="$HOME/forecasts/calibration.jsonl"
```

`aggregate.py --track-log` is the exception: it always needs an explicit path, because it is an
optional weighting *input* rather than the ledger the toolkit reads and writes by default.

## Using it in each harness

The playbook is plain Markdown and the tools are plain CLIs, so portability is just
"point the agent at `SKILL.md` and let it run `scripts/*.py`".

- **Claude (Cowork / Claude Code):** the folder is already a valid skill — `SKILL.md` has the
  `name`/`description` frontmatter. Symlink or copy it into your skills directory
  (e.g. `~/.claude/skills/superforecasting`) to have it auto-discovered, or just open the
  project and reference `SKILL.md`.
- **Codex / Aider / other agents:** these read a project context file. `AGENTS.md`
  (included) points them at `SKILL.md` and the tools. Add the repo to the agent's context, or
  paste `SKILL.md` into the system prompt. The scripts run the same everywhere.
- **Ensemble across all of them:** fill `templates/question-packet.md`, give the identical
  packet to each agent independently, collect their `FINAL PROBABILITY` lines, and pool with
  `scripts/aggregate.py`. Use `templates/ensemble-compile.md` to record and reconcile.

## Design choices
- **Stdlib-only Python** so it runs anywhere with zero setup; the language is an implementation
  detail — any harness can call the CLIs.
- The playbook starts with comparable cases or an explicit judgmental prior and calls for
  evidence-based revisions and scoring after resolution.
- The default binary pool uses the geometric mean of odds. Extremizing is off by default.
- **Append-only forecast ledger**: new forecasts, belief updates, resolutions, and supersessions
  are JSONL events; readers fold them into current snapshots for listing/scoring. Updates preserve
  the full `prob_history` trajectory and resolve on the latest probability. Supersessions preserve
  that trajectory but are excluded from Brier/RPS scoring; do not move probability for bookkeeping.
- **Ordered numeric distributions**: distributions over declared bins use Ranked Probability
  Score (RPS), which rewards near misses, and are reported separately from binary Brier.
- **Rationale quality matters**: the final prose is checked for markers such as statistical
  reasoning, sourcing, clashing forces, updating logic, and probability/rationale alignment.

## Sources
Tetlock & Gardner, *Superforecasting* (2015); Good Judgment Project / IARPA ACE; forecast
aggregation literature (geo-mean of odds, extremizing); Brier (1950) & Murphy (1973)
decomposition. Full links in the `references/` files.

`references/ten-commandments.md` is a **paraphrased summary with commentary**, not the book's
text. Read the book for the original.

## Contributing / local setup
If you clone this repo to work on it, run `tools/install-hooks.sh` **before your first commit** —
git does not clone `.git/hooks`, so a fresh checkout has no commit guard until you install it.
The installer keeps the index checker with Git's hooks so linked worktrees can use it.

On pushes and pull requests, hosted CI checks the Git index for private paths and runs
the Python 3.8–3.15 matrix. The suite also runs the quick start with a synthetic ledger,
checks relative documentation links, and checks that every formal configuration is registered.
The [Oracle campaign](formal/README.md#oracle-ci) runs on pushes to `main` and can be dispatched there.
The [main ruleset](https://github.com/sloik/superforecasting/rules/28635956) requires an up-to-date
pull request and all eight hosted test jobs. If the matrix job names change, update the ruleset's
check names too. Oracle runs after merge.

## License
MIT — see [LICENSE](LICENSE).

## Formal verification

The forecast lifecycle has an executable TLA+ model and exhaustive Python
conformance checks. Run `python3 -m unittest discover -s tests` for all tests;
see [formal/README.md](formal/README.md) for the pinned TLC command, invariants,
finite bounds, deliberate defect controls, and Oracle ARM64 CI operations.
This verifies the modeled binary lifecycle under explicit bounds; it does not
prove every statistical algorithm or predict forecasting accuracy.
