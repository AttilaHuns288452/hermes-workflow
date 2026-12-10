---
name: ml-trading-bots
description: Build ML trading signal bots with honest backtests.
---

# ML Trading Signal Bots

Class: building/validating ML signal bots (daily bars). Governed by the user's quant-grade standard: state edge thesis + failure mode, no lookahead, walk-forward not single split, significance over pretty curves, cost-aware from line one, regime filter mandatory, kill switches before "done", backtest and live share ONE code path. Skeptic first: assume overfitting until cross-validated.

## Protocol (in order)

1. **Intake first** (user's rule — do not silently default): instrument/venue, timeframe & horizon, capital/risk envelope, data access, edge hypothesis in one sentence, regime scope. Propose defaults, get confirmation.
2. **Data**: yfinance daily OHLCV (flatten MultiIndex columns via `get_level_values(0)`). Fincept/LLMQuant MCP available as cross-check — see `references/fincept-llmquant-data.md`.
3. **Features**: momentum (ret_1/5/10, mom20), RSI14 (Wilder), MACD, realized vol, SMA distances 5/20/60/200, vol_z, range%, distance-from-60d-high, dow/month. 17 features, FIXED hyperparams — never tuned per asset (that is overfitting by construction).
4. **Target**: `sign(next_close/close - 1)`. **Must drop y==0 rows** — np.sign's 0 class silently makes the classifier 3-class and `predict_proba[:,1]` becomes P(flat)≈0, so the bot shorts everything. See pitfalls.
5. **Model**: HistGradientBoosting; soft-vote ensemble (HGB+LR+RF50) was better on crypto, worse on equities — make it a flag, default hgb.
6. **Validation**:
   - Walk-forward floor: expanding window, retrain every 21 bars, predict strictly out-of-sample.
   - **Cross-ticker test = the overfitting detector**: train ONLY on 10-12 OTHER tickers' history (strictly before each target date), trade the target. If Sharpe collapses vs own-data, the edge was memorization. Run this before trusting any result.
   - Evidence: general 12-name mixed-sector pool (0.75) ≈ own-ticker (0.82, contains unearned luck) > 3-name peer pool (0.34 — too little data, peer noise). More tickers = better; sector relevance does NOT matter.
7. **Costs from line one**: 10bps/side (BingX taker ~5bps + slippage ~5bps), inside the P&L loop, charged on every position change.
8. **Metrics that matter**: Sharpe, t-stat = Sharpe·√years (significance bar 2.0; label every result), maxDD, trades ≥ 100, profit factor WITH top-5 winning days removed (edge must survive), true directional accuracy = `(pos_prev·rets > 0)` on active days. Never `(strat>0)==(rets>0)` — it credits flat days.
9. **Regime filter**: 200d trend gate on all entries (fixed the short-the-bull disaster: NVDA −75% → +70%). Vol-targeted sizing HURT this edge (cut the good high-vol days) — test every sizing idea, don't assume.
10. **Risk module** (separate file, never hardcoded in signal logic): fixed notional, max concurrent positions, daily-loss breaker, consecutive-loss stop, manual kill flag (file-based). Kill switches are spec, not afterthought.
11. **Paper trade forward before any exchange wiring**: same code path, daily cron, CSV trade log. Only after forward results track the backtest does the exchange executor get built.

## Architecture (user's standard)
`signal_engine.py` (pure logic, no I/O) → `risk_manager.py` (sizing + kill switches) → `backtester.py` (imports signal_engine — never a duplicated backtest-only signal) → `paper_trader.py` / `executor.py` (exchange, gated by key + flag). Pine v5 mirror for TradingView alerts if requested.

**The cross-asset feature basis must be identical in backtest and live.** If the
pool is derived from the traded list (`pool = targets - self`), adding one traded
symbol silently changes every existing symbol's cross-asset features (breadth,
basket return, and therefore the regime label) — a model change disguised as a
config change — and live can end up training on a 2-sibling pool while the
backtest tools use a 10-symbol default. Pin the pool explicitly to the validated
default and assert in a test that it is not re-derived from the target list. When
the universe does change, derive each test's expected row count from the constant
(`len(TARGETS)`), never a literal — a widened universe otherwise fails a dozen
tests that were really asserting "3".

## Liveness invariants (a bot that is "running" is not a bot that trades)

Check these before believing any status line. Each one has silently produced a
bot that logged signals for weeks while executing nothing.

1. **Every bot needs an exit path that does not depend on the model.** A
   statistical-only exit (`cal <= 0.45 AND not trend_up`) never fires while a
   position trends — the position pins the symbol forever and every later entry
   is swallowed by "already in position". Add a max-hold backstop (calendar days
   for daily bars, minutes for intraday) checked BEFORE the fresh decision.
   Tune the cap by A/B against hold-until-exit; judge on *positive on every
   asset*, not on the best aggregate (one asset can carry an aggregate that
   loses on another), and check sub-period stability — if every variant loses in
   the last third, the cap is noise and you pick it for operational reasons.
2. **Counters must count realized closes, not rows that look like closes.** A
   SELL row only closes something when it carries `pnl`; no-op "no open position
   to close" rows otherwise inflate `trades` forever. Grep every consumer of a
   trade count — the same bug lives in sibling bots until you sweep them. The
   same sweep applies to the action VOCABULARY: an audit/report/diagnostic that
   filters `action == "BUY"` or `== "SELL"` keeps running and silently
   under-reports the moment a new verb (SHORT/COVER) exists, and a P&L sign that
   is not inverted for shorts reports losses as gains.
3. **Size to the risk envelope the venue client actually enforces.** If sizing
   asks for `equity * pct` while the client caps notional, every order is
   rejected before reaching the exchange and the bot never trades. Clamp sizing
   to the cap so the configured limit IS the size, and read the cap from config
   (never hardcode it). Assert `0 < size <= cap` for every symbol.
4. **One scheduler per job.** Two schedulers on the same task triple-write the
   ledger and corrupt every downstream count. Own each job in exactly one place
   and make writes idempotent (upsert keyed on the natural key, with a lock and
   atomic replace), then prove it by running the job twice and diffing row count.
5. **Prove execution with an artifact, not a log line.** Place a real venue
   order, see the position, close it, confirm flat, reconcile the fee drift.
   "Scheduled and logging" proves a process ran, not that it can trade.
6. **A judgment layer must be provably able to REJECT.** A veto / CEO / review
   layer whose provider fails closed-to-approve is worse than no layer: it
   manufactures confidence. Two silent failure modes, both live for a long time
   before anyone noticed: (a) the configured fallback model is not installed, so
   every call 404s; (b) the code then auto-approves by design "because
   commentary cannot veto in degraded mode". Check the provider's actual model
   list against the configured name, then drive the layer with an input that
   SHOULD be refused and assert the verdict flips. A check that only ever
   returns one answer is not a check — report it as broken, not as passing.

   **Prefer a decision model over a chat model for this slot.** A model that
   takes a typed question and returns a probability (Jev: `noul` / `choice` /
   `score`) gives a threshold you can set and a verdict you can later score
   against outcomes; a chat model returns prose you have to parse and cannot
   validate. Measured: the chat path approved 14 of 15 reviews across five
   models, while the decision model returned 0.75 on valid setups and 0.02-0.03
   on invalid ones. Before declaring such a model absent, check its documented
   transport — these often live on a dedicated endpoint and never appear in a
   chat-completions model list, so probing the wrong surface reports a false
   negative. Integrate it only where the input is something the code has not
   already compressed into a number; see `references/adaptive-loop.md` for the
   measured scorecard of which slots it wins and which it loses.

   **Wire every decision point through ONE transport helper.** The judge is
   called from several places (entry veto, news materiality, order sanity,
   hypothesis pick), and each caller expects `None` on failure so it can keep
   working. That fail-open contract is why a moved endpoint degrades silently:
   every slot loses its judgment at once and the logs still look plausible. One
   `systemone(state, questions, model)` function should own key loading, URL,
   session header and parsing; secondary consumers import it instead of
   copy-pasting the HTTP call. Assert **model identity** in the daily selfcheck:
   the `model=` string must name the model that actually answered (`luna/...`,
   `jev/...`), not a label hardcoded before the swap. A layer that quietly fell
   back to a weak chat model still passes a "can it reject?" test, so identity
   is the check that catches the fallback.
7. **A one-sided gate is a throughput ceiling, not a filter.** A long-only bot
   with "enter only above the 200-day" takes ZERO trades in a downtrend — not
   fewer, none — so the evidence loop cannot advance however long it runs. Before
   concluding a strategy has no edge, check it was ever allowed to take the other
   side: tabulate the funnel (decision-layer entries → blocked-by-each-gate →
   actual opens) and name the gate that eats the rows. Compute the ceiling too:
   slots x (365/hold_days) is max trades/year, and the slot count is
   `total_exposure_cap / position_size` — so adding symbols adds setups but NOT
   throughput. Enabling shorts is a code change, not a flag: the ledger needs
   distinct verbs (BUY/SELL open+close long, SHORT/COVER open+close short) or a
   restart cannot tell "SELL that closed a long" from "SELL that opened a
   short and silently forgets or duplicates every short. Route both directions
   through the SAME gate function so a short can never take a weaker path into
   the market, and invert P&L/MTM from the stored direction rather than at each
   call site.

   **Sharing the gate function is not enough — every threshold inside it must
   compare MAGNITUDE.** A short's edge is negative, so `edge < 2*MIN_EDGE` is
   always true for a short and the gate vetoes every one of them however strong
   the signal. Measured: a −0.0137 edge refused by a 0.002 bar (6.8x stronger
   than the gate claimed to require) and the bot logged a plausible-looking
   ABSTAIN for eight straight days. Same family: `max(edge, 0)` in Kelly-style
   sizing sizes every short to zero. Sweep every `edge <`, `edge >=`, `max(edge`
   and ask what the line does when the sign flips; use `abs(edge)` everywhere.
   Assert it structurally — a test that greps the gate line for `abs(` is one
   line and catches reinjection. Then treat a gate's own ABSTAIN note as a
   testable claim: when it says "requires edge >= X", recompute that row's edge,
   because a message quoting a threshold the signal actually clears is a
   comparison bug, not a marginal signal. A dormant copy of the bug in an
   unreached branch (sizing called without `edge=`) gets documented, not fixed
   blind.
8. **A daily cron on a desktop is not a daily job.** `5 8 * * *` does not fire
   late: if the machine is off or asleep at that minute the day is silently
   skipped, and `anacron` does not cover user crontabs. On a desktop that is off
   most mornings the "continuous" loop only runs on days it happens to be awake —
   a much better explanation for a stalled trade count than the strategy. Give
   each daily job an idempotent date stamp (write the UTC date on success only,
   skip when it already matches today), then add `@reboot` and hourly catch-up
   entries; the stamp makes the extra invocations free.
   - Stamp in the WRAPPER, after the run. `exec python ...` replaces the shell,
     so anything written after it never executes and the stamp never lands.
   - **Never add a catch-up entry to an order-placing job before it has a
     same-day guard** — an hourly entry on a guardless bot fires 24 real orders a
     day. Add the guard first, then prove it by running the wrapper twice and
     confirming the second invocation logs a skip.

## Optimizing a bot without changing its signals

A performance fix that skips work must reproduce the exact same inputs, or it
silently trades differently. When the caller only reads the final row's
prediction, replicating a single fit is valid — but the fit must use the SAME
training cutoff the original loop used. A retrain-every-N loop predicts the tail
from the LAST retrain index, not from the final row:
`last = min_train + ((n-1-min_train)//RETRAIN_EVERY)*RETRAIN_EVERY`.
Fitting at `n-1` instead moved `expected_return` enough to flip decisions while
`cal_prob_up` matched — always diff EVERY prediction field to ~1e-12, not just
the one you think matters. Measure CPU before and after and report wall clock
too: capping BLAS/OpenMP threads can halve CPU while doubling runtime, which is
the wrong tradeoff for a daily job.

## Looking for signal in NEW data (before more model work)

When the existing feature set tests at chance, the next move is different data —
not more tuning. Run these gates in order; each has killed a candidate that
looked promising.

1. **Triage backtestability first.** Probe for a history endpoint and inspect the
   response shape before writing any experiment code. Snapshot-only sources cannot
   be evaluated retrospectively — the only honest experiment is forward collection.
2. **Measure the metric's own noise before scheduling a collector.** Take repeated
   back-to-back snapshots; if the value swings across its range in seconds, widen
   the measurement window (more book levels), not the sampling rate.
3. **Replication gate.** The feature must point the same way on independent
   symbols and time windows. 1 of N above threshold at N tests is the
   false-positive rate, not a discovery.
4. **Lift gate.** Wire it into the real multivariate walk-forward and re-measure.
   A univariate survivor that moves model AUC by ~0 has no lift. Univariate AUC
   and model AUC are different measurements — never quote the first as evidence
   about the second.
5. **Cost gate.** Convert AUC to expected bps and compare against MEASURED
   round-trip cost. AUC 0.55 on a ~3% daily move implies roughly 10-30bps; if
   measured cost is 36-39bps the edge does not pay for itself however real it is.

Prefer **reduction** over addition. A lean subset can beat the full feature set —
a 2-feature calendar model scored 0.539-0.555 across three assets while the
20-feature model scored 0.4901 on the same pipeline. Score feature groups in
isolation first, then combine only groups that cleared chance alone.

A self-improving search needs three parts, and a fixed menu is none of them:
**a ledger** (every hypothesis + result, deduped by hash so nothing is retested),
**a generator** (composes feature groups x horizons, expanding rather than a
fixed list), and **history actually being read** (the generator skips tested
hypotheses). Re-testing the same menu weekly and storing the results is a
selection loop; calling it learning is how "self-improving" gets faked. Verify
the claim by grepping for readers of the results file and for any mutation/
sampling code.

See `references/validation-pitfalls.md` §9-14 for the measured numbers, §7b
before quoting any survivor count (significance computed on overlapping windows
manufactures winners rather than errors, so it survives review), and §14 before
trusting any walk-forward figure at all — a non-reproducible result is not a
result.

**A third search space is not worth building until the first two are clean.**
Barrier labels, alternate target definitions, and new feature groups all share
the same features and the same overlap structure — if price and funding both
test at chance under a corrected statistic, a path-based relabelling of the same
inputs answers nothing. Build the corrected statistic first, then the space.

## Making it actually learn (evidence → behaviour)

A search that records results is NOT a learning system. The only test that
matters: does the trading path behave differently because of what was learned?
Three ways this silently fails — check all three before claiming a bot learns.

1. **Nothing consumes the output.** Grep the decision path for the learned
   artifact. If `paper_trader`/`executor` never reads the ledger, champions or
   state file, the system is writing a diary. Make the trader load the learned
   parameters before every decision, and make a stale/missing file fall back to
   prior behaviour rather than crash the daily job.
2. **A gate no candidate can pass is a learning rate of zero.** AND-ing several
   promotion gates is statistically defensible and operationally fatal: if the
   best arm sits at 23 trades against a 30-trade floor, no arm is ever eligible
   and the bot can run for years unchanged. Count how many candidates have EVER
   passed; zero means the gate is the bug, not the candidates. Replace the
   binary cliff with continuous allocation (see `references/adaptive-loop.md`).
3. **Zero edge must not mean zero trades.** Size 0 → no fills → no new evidence
   → posterior never moves → permanently size 0. A learning system that can
   switch itself off cannot learn. Keep a small exploration fraction (order 5%
   of normal size) purely to generate evidence; when a real edge appears the
   computed multiplier overtakes the floor automatically.

Blend evidence by **precision, not by sample count**. Two live trades that lost
16% and 8.7% dragged a count-weighted posterior from +19.91 bps to −118 bps and
would have shut the bot off permanently; inverse-variance weighting gave the
same two trades 1.9% weight and a −3.62 bps posterior. Weight follows
`n / variance²`, so thin evidence barely moves a large prior and the estimate
migrates to reality as trades accumulate — that migration IS "gets smarter the
longer it runs", and it must be a property of the math, not a hope.

State costs the way the venue charges them: **fees and slippage per side, the
bid-ask spread crossed ONCE per round trip** (`2*fee + spread + 2*slippage`).
Writing `2*(fee+spread+slippage)` double-counts the spread and reported 76 bps
against a measured 36-39 bps — a bar so high nothing could ever clear it.
Cross-check any cost constant against one real filled round trip before sizing
logic depends on it.

Run `.venv/bin/python tools/selfcheck.py`-style assertions in the daily job: the
learned artifact is fresh, the trader reads it, the exploration floor is active,
cost is inside the measured band, and the judgment layer can still reject. Every
check should map to a defect that once ran silently.

## Project state
`~/Documents/Projects/signal-bot/` — all modules built and verified. Paper:
6 symbols (BTC/ETH/SOL/ADA/XRP/DOGE-USD), 2 USDT/trade, $200 paper, shorts
enabled behind `SB_ALLOW_SHORTS` (0 restores long-only).
`~/Documents/Projects/scalper-bot/` holds the exchange-bound bot
(`production_bot.py` is the only file that calls `place_order`). The cross-asset
pool is pinned to the validated 10-symbol default, NOT derived from the traded
list. Do NOT re-run the whole config search — see `references/results-log.md`.

Both daily wrappers carry a UTC date stamp (`.paper_daily.last`,
`.production_run.last`) with `@reboot` and hourly catch-up cron entries, because
this desktop is off across most scheduled slots. Re-invoking them is a no-op.

## Reporting a negative result (this user's standard)
When a corrected statistic destroys an earlier finding, **go back and rewrite the
report in place** — do not append a correction while leaving the inflated table
above it as the headline. Also rewrite any generated log that a human will open
first; a stale log file with good numbers is worse than no log, because it is
the artifact they will read. Keep the superseded version under an obvious name
(`*_STALE_*`) rather than deleting it, so the discrepancy stays auditable, and
say plainly which number was wrong, why, and what replaced it. "I found a bug in
my own significance testing" is the most valuable sentence in such a report —
lead with it rather than burying it.

**A written status claim goes stale like any other measurement.** Re-probe a
failing check before repeating the previous report's diagnosis; a "layer X is
dark" note can outlive its bug, and repeating it keeps a fixed system documented
as broken.

## References
- `references/adaptive-loop.md` — continuous allocation vs promotion cliffs, precision-weighted evidence blending, and the measured scorecard for a decision-model (Jev) judgment layer: which slots it wins, which it loses, and how to probe for it
- `references/validation-pitfalls.md` — metric/target bugs that cost real debugging time: §7b on the overlap artifact corrupting significance tests (read before quoting any survivor count), §14 on reproducibility and feature-group wiring, the overfit measurement battery, and §9-13 on data-source triage, collector-noise measurement, the replication and lift gates, feature dilution, and search-space hygiene
- `references/fincept-llmquant-data.md` — Fincept/LLMQuant MCP access + credit tiers
- `references/results-log.md` — backtest matrix by config, cross-tests, significance status
