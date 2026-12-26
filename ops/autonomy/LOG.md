# Maintenance log

Newest entry first. Every run of the maintenance agent appends one entry —
including runs that change nothing. Format:

```
## YYYY-MM-DD — <short title>
- **Report:** status, issue codes seen
- **Decision:** what was done and why (or why nothing was)
- **Change:** commit(s), files, tests added
- **Watch next:** what the next run should check
```

## 2026-12-26 — Improve day: FRED adapter transport paths covered by tests (76% → 92%)
- **Report:** fetched at 06:31 UTC. Status `warn`, same 2 issues:
  `log.warning.fred.curl_blocked` and `log.warning.fred.httpx_blocked`
  (10× each, unchanged, the stale tally from the 12-19..21 outage).
  `failing_jobs` empty, so the 12-25 `fred` run succeeded (4th clean
  day). Live is `fe0cf43`; `deploy.events[0]` is `deployed_docs`
  (yesterday's log), no refusals or rollbacks. Strategy lab unchanged:
  74 trials, bar 4.38, all 8 candidates rejected, nothing waiting or
  changed.
- **Decision:** improve day (Sat). No fail or warn needs a fix: the two
  warnings are history, not new blocks. Picked one improvement tied to
  the recurring FRED warnings: adapter robustness via test coverage.
  `adapters/macro/fred.py` was at 76%. No test covered the plain HTTP
  200 path, the 429 backoff (it must not switch to curl), the real curl
  subprocess handling (exit code, stderr cap), or `fetch_all`. No
  strategy-lab candidate this week: every one added raises the bar for
  all of them, and no idea that differs in kind from the 8 rejected ones
  has evidence behind it yet.
- **Change:** `122fb66`, tests only, in
  `tests/infrastructure/test_fred_fallback.py` (8 new, hermetic, no
  network): 200 parses without curl and sends the right query; 429 backs
  off over httpx; an exhausted 429 reports "rate limited"; a 403 episode
  that clears on the next try returns the data; curl success parses
  stdout with a fixed argv and URL; curl failure raises `FredError` with
  stderr capped at 200 chars; `fetch_all` spaces requests (none before
  the first), concatenates, and stops at the first definitive failure.
  Mutation-checked: removing the 429/curl distinction, the stderr cap or
  the first-request spacing each fails a new test. ruff, mypy, full
  pytest (1590 passed) green. No source change, frontend untouched.
- **Noticed, not acted on:** the existing
  `test_missing_curl_binary_raises_frederror` takes ~20 s because it
  really sleeps through 5 backoffs (not patched). That is harmless, but
  it would be a one-line speed-up on a later improve day.
  `ruff format --check` reports 62 files unformatted from before this
  change; that is not a gate.
- **Watch next:** confirm `122fb66` shows `deployed` (test-only, so it
  should be uneventful). FRED counts should stay at 10.

## 2026-12-25 — FRED healthy (3rd clean day); stale FRED warnings unchanged; no code change
- **Report:** fetched at 06:31 UTC. Status `warn`, same 2 issues:
  `log.warning.fred.curl_blocked` and `log.warning.fred.httpx_blocked`
  (10× each, unchanged). `failing_jobs` empty, so the 2026-12-24 `fred`
  run succeeded; the warnings remain the leftover tally from the
  12-20/12-21 outage. Live is `978784f`; `deploy.events[0]` is
  `deployed_docs` (yesterday's log), no refusals or rollbacks. Digest
  `ok`: feed 35 min old, 26 awaiting their horizon, none overdue, last
  retrain 0.1 days ago, alerting configured. 24-hour lane champion
  `auto_eurusd_1h_20261221_233839`, 0 floor failures: 114 windows at
  50.9% vs 51.68% breakeven, CI [41.8%, 59.9%], not significant; weekly
  Brier 0.2447 (prev 0.2523); last challenger rejected on the 0.002
  margin. 5-day lane baseline rule, 20 windows at 60.0%, not
  significant. Strategy lab unchanged: 74 trials, bar 4.38, 8
  candidates.
- **Decision:** fix day (Fri). No failing job, no new or growing
  warning, no regression. Nothing to fix; suppressing the stale tally
  would hide a real past outage.
- **Change:** none (log only).
- **Watch next:** FRED counts should stay at 10 (a rise means the block
  is back: owner action). Saturday 12-26 is the improve day.

## 2026-12-24 — FRED stays healthy (2nd clean day); stale FRED warnings unchanged; no code change
- **Report:** fetched at 06:31 UTC. Status `warn`, same 2 issues as
  yesterday: `log.warning.fred.curl_blocked` and
  `log.warning.fred.httpx_blocked` (10× each, `tally_since`
  2026-12-20T06:40Z). Counts did not grow and `failing_jobs` is empty, so
  the 2026-12-23 06:42 `fred` run also succeeded; the warnings are the
  leftover tally from the 12-20/12-21 outage. Live is `d0bfc6c`;
  `deploy.events[0]` is `deployed_docs` (yesterday's log), no refusals or
  rollbacks. Digest `ok`: feed 35 min old, 25 awaiting their horizon, none
  overdue, last retrain 0.2 days ago, alerting configured. 24-hour lane
  champion `auto_eurusd_1h_20261221_233839`, 0 floor failures: 113
  windows at 51.3% vs 51.67% breakeven, CI [42.2%, 60.3%], not
  significant; weekly Brier 0.2291 (prev 0.2628); last challenger
  rejected on the 0.002 margin. 5-day lane baseline rule, 20 windows at
  60.0%, not significant. Strategy lab unchanged: 74 trials, bar 4.38,
  8 candidates.
- **Decision:** fix day (Thu). No failing job, no new or growing
  warning, no regression. Resetting or suppressing the stale tally in
  code would hide a real past outage, so nothing to do.
- **Change:** none (log only).
- **Watch next:** FRED counts should stay at 10 (a rise means the block
  is back: owner action, as noted 12-21) and should clear at the next
  rebuild. Saturday 12-26 is the improve day.

## 2026-12-23 — `job.fred` cleared on its own; residual FRED warnings are stale tallies; no code change
- **Report:** fetched at 06:31 UTC (before today's 06:42 `fred` run).
  Status `warn`, 2 issues: `log.warning.fred.curl_blocked` and
  `log.warning.fred.httpx_blocked` (10× each, unchanged from yesterday).
  `job.fred` is gone and `failing_jobs` is empty, so the 2026-12-22
  06:42 `fred` run succeeded: the FRED block cleared on its own on
  2026-12-22 (first success after failures on 12-19, 12-20, 12-21). The
  recurring counts did not grow (still 10, `tally_since`
  2026-12-20T06:40Z = last rebuild), so they are left over from the 12-20
  and 12-21 runs, not new blocks. Live is `0c65fb6`; `deploy.events[0]`
  is `deployed_docs` (yesterday's log), no refusals or rollbacks. Digest
  `ok`: feed 35 min old, 25 awaiting their horizon, none overdue, last
  retrain 0.2 days ago, alerting configured. 24-hour lane now has a
  champion, `auto_eurusd_1h_20261221_233839` (live since 12-21 23:38Z):
  112 windows at 52.7% vs 51.67% breakeven, CI [43.5%, 61.7%], not
  significant; weekly Brier 0.2386 (prev 0.2860). 5-day lane baseline
  rule, 20 windows at 60.0%, not significant. Strategy lab unchanged: 74
  trials, bar 4.38, 8 candidates, nothing waiting or changed.
- **Decision:** fix day (Wed). No failing job, no regression. The two
  warnings describe a real past outage and will age out of the tally on
  the next restart; suppressing or resetting them in code would hide
  history, so I left them.
- **Change:** none (log only).
- **Watch next:** confirm today's 06:42 `fred` run also succeeded (no
  `job.fred`, FRED warning counts still 10). If the counts rise, the block
  is back: owner action (FRED API key or other egress) as noted on 12-21.
  Watch the new 24-hour champion's floor re-checks.

## 2026-12-22 — `job.fred` still blocked (4th day, owner action needed); no code change
- **Report:** fetched at 06:31 UTC (before today's 06:42 `fred` run).
  Status `warn`, "3 issue(s) need attention": `job.fred` (warn, "FRED
  failed for DGS2 after 5 attempts: FRED curl fallback failed … 403"),
  plus `log.warning.fred.curl_blocked` and
  `log.warning.fred.httpx_blocked` (10× each), which are the same root
  cause surfaced from `recurring`. `failing_jobs`: `fred` at
  2026-12-21T06:42Z. Live is `2e6b787`; `deploy.events[0]` is
  `deployed_docs` (yesterday's log), no refusals or rollbacks. Digest
  `ok`: feed 35 min old, 25 awaiting their horizon, none overdue, last
  retrain 0.3 days ago, alerting configured; 111 windows at 51.4% vs
  51.67% breakeven, CI [42.2%, 60.4%], not significant. Strategy lab
  unchanged: 74 trials, bar 4.38, all 8 candidates rejected, nothing
  waiting or changed.
- **Decision:** fix day (Tue). All three issues are the FRED block of
  the VPS IP diagnosed on 12-21: both transports get a hard 403 on every
  attempt, now four days running. The adapter behaves as designed (it
  retries, falls back, backs off, logs). Nothing in code can fix an
  upstream access block without evading it (not acceptable) or a FRED
  API key (a secret only the owner can provision). Silencing or
  downgrading the warnings would hide a real outage, so I left them.
- **Change:** none (log only).
- **Watch next:** owner: confirm from the VPS whether
  `fred.stlouisfed.org` answers at all; if not, provision a FRED API key
  as an env var (then the adapter can move to the keyed endpoint) or
  change egress. Agent: do not touch the retry logic again; note the
  date if `job.fred` clears on its own.

## 2026-12-21 — `job.fred` persists: VPS blocked by FRED (403 on both transports); no code change
- **Report:** fetched at 06:31 UTC and again at 06:45 UTC, after the
  daily `fred` run. Status `warn`. `job.fred` (warn): "FRED failed for
  DGS2 after 5 attempts: FRED curl fallback failed for DGS2: curl: (22)
  … 403"; `failing_jobs` has `fred` at 2026-12-20T06:42Z and again at
  2026-12-21T06:42Z. After today's run, `recurring` raised
  `log.warning.fred.httpx_blocked` and `log.warning.fred.curl_blocked`
  (10× each, i.e. the 5 retry attempts per run). Live is `7b1ca5d`;
  `deploy.events[0]` is `deployed` (`d96b6ec` + log), no refusals or
  rollbacks. Digest `ok`: feed 35 min old, 11 awaiting their horizon,
  none overdue, last retrain 0.3 days ago, alerting configured. H1
  baseline rule, 110 windows at 52.7% vs 51.67% breakeven, CI [43.5%,
  61.8%], not significant; weekly Brier 0.2374 over 120 calls (prev
  0.2890), not flagged. D1 baseline rule, 19 windows at 57.9%, not
  significant. Strategy lab unchanged: 74 trials, bar 4.38, 8
  evaluated, none passed, nothing waiting or changed.
- **Decision:** fix day (Mon), but no code change. Yesterday's fix works
  as designed: every attempt now tries httpx and then curl and backs off
  (the warnings show it). But both transports get a hard 403 on all 5
  attempts, three days running (12-19, 12-20, 12-21). This is the case
  yesterday's entry flagged: FRED is blocking the VPS IP for longer than
  one episode. It is not an adapter bug, and no code-only change can fix
  it without evidence. Spoofing a browser fingerprint would mean evading
  the site's access control, so I won't do that. Using the keyed
  `api.stlouisfed.org` endpoint needs a secret, which only the owner can
  provision. Impact is limited: the cached `macro_series` simply stop
  advancing, so only the `+macro` challengers see stale macro inputs
  (neither lane has a champion; both run the baseline rule).
- **Change:** none (log only).
- **Watch next:** owner action likely needed: check whether the VPS IP
  can reach `fred.stlouisfed.org` at all (`curl -sI
  "https://fred.stlouisfed.org/graph/fredgraph.csv?id=DGS2"`). If it
  can't, options are a FRED API key (keyed endpoint, adapter change
  after the key exists as an env var) or another egress. Do not keep
  changing the retry logic. If `job.fred` clears on its own, note the
  date. If macro staleness starts showing up as a feature/data-age
  issue, treat that as a separate issue.

## 2026-12-20 — `job.fred` warn: FRED 403 now retried through the curl fallback
- **Report:** fetched at 06:31 UTC. Status `warn`, headline "1 issue(s)
  need attention." One issue: `job.fred` (warn), "FRED returned 403 for
  DGS2"; `failing_jobs` has `fred` at 2026-12-19T06:42Z, right after
  the restart for `bdb3dc3`. `recurring` empty, no notes. Live is
  `bdb3dc3`; `deploy.events[0]` is `deployed` (yesterday's 422 fix
  `035ec64` plus its log), no refusals or rollbacks. Digest `ok`:
  market closed, 27 awaiting their horizon, none overdue, last retrain
  1.7 days ago, alerting configured. H1 baseline rule, `floor_failures`
  0, 109 windows at 53.2% vs 51.67% breakeven, CI [43.9%, 62.3%], not
  significant; weekly Brier 0.2457 over 96 calls, not flagged. D1
  baseline rule, 19 windows at 57.9%, not significant. Strategy lab:
  74 trials, bar 4.38, 8 evaluated, none passed backtest, nothing
  waiting or changed.
- **Decision:** fix day (Sun) with one warn. The cause is in the
  adapter: `_fetch_one` treated every non-200 except 429 as definitive,
  so a 403 (the WAF refusing the client, the same episodic block the
  adapter already handles for stream resets) raised at once, skipping
  both the curl fallback and the backoff retries. Because DGS2 is the
  first series, one 403 failed the whole refresh. 404 and other
  statuses stay definitive.
- **Change:** `d96b6ec`. `infrastructure/adapters/macro/fred.py`: a 403
  now takes the same path as an `httpx.HTTPError` (try curl, then back
  off and retry). 3 tests in `tests/infrastructure/test_fred_fallback.py`:
  a 403 falls back to curl; a 403 that never clears runs out of retries
  with `FredError`; a 404 never reaches curl. Both 403 tests fail
  without the fix. ruff, mypy, full pytest (1582 passed) green.
  Frontend untouched.
- **Watch next:** confirm `d96b6ec` shows `deployed`. The next daily
  `fred` run should clear `job.fred`. If it still fails, the note will
  read "curl fallback failed … after 5 attempts", which would mean the
  VPS IP is blocked for longer than one episode, not a code bug.

## 2026-12-19 — Improve day: non-numeric backtest params return 422, not 500
- **Report:** fetched at 06:31 UTC. Status `ok`, headline "Everything
  ran and nothing needs attention." No issues, `failing_jobs` empty,
  `recurring` empty, no notes. Live is `cde06ba`; `deploy.events[0]` is
  that log commit `deployed_docs`; no refusals or rollbacks. Digest
  `ok`: market closed, 27 awaiting their horizon, none overdue, last
  retrain 0.7 days ago (weekly retrain ran), alerting configured. H1
  baseline rule, `floor_failures` 0, 109 windows at 53.2% vs 51.67%
  breakeven, CI [43.9%, 62.3%], not significant; weekly Brier 0.2505
  over 111 calls (prev week 0.289), not flagged; regularized+macro
  challenger Brier 0.2537 misses the 0.248 floor. D1 baseline rule, 19
  windows at 57.9%, not significant, weekly Brier 0.201 over 4 calls;
  technical challenger 0.2613 misses the floor. Strategy lab: 74
  trials, bar 4.38, 8 evaluated, none passed backtest, nothing waiting
  or changed.
- **Decision:** improve day (Sat) with nothing at fail or warn. Looked
  into the `build_strategy` question from 2026-12-12 and confirmed it is
  a bug: params are coerced with `int()`/`Decimal()`, so `"abc"`, `null`
  or `""` raised a bare `ValueError`/`TypeError`/`InvalidOperation`.
  Neither `POST /backtest` nor `/backtest/compare` catches those, so bad
  user input gave an unhandled 500 and a Traceback in the logs. Turned
  down shrinkage again: the H1 week is 0.2505 and falling, and it is
  still the baseline rule's own noisy score. No strategy-lab candidate
  this week.
- **Change:** `035ec64`. `domain/backtest/strategies/registry.py`:
  `build_strategy` re-raises coercion failures as
  `ValidationError(field="strategy_params")`, chained from the
  original. The existing handler turns that into a 422, and `/compare`
  turns it into a 400 as it does for other bad input. 5 parametrised
  regression tests in `tests/domain/backtest/test_strategy_registry.py`
  cover all three exception types across all three strategies. ruff,
  mypy, full pytest (1579 passed) green. Frontend untouched: no
  response shape changed.
- **Watch next:** confirm `035ec64` shows `deployed` (not rolled back)
  and that no Traceback or recurring warning appears.

## 2026-12-18 — Report clean, `h1.calibration_week` stays clear (Brier 0.252); no code change
- **Report:** fetched at 06:31 UTC. Status `ok`, headline "Everything
  ran and nothing needs attention." No issues, `failing_jobs` empty,
  `recurring` empty, no notes. Live is `2be929e`; `deploy.events[0]` is
  that log commit `deployed_docs`; no refusals or rollbacks. Digest
  `ok`: newest bar 35 minutes old, 26 awaiting their horizon, none
  overdue, last retrain 6.7 days ago, alerting configured. H1 baseline
  rule, `floor_failures` 0, 109 windows at 53.2% vs 51.67% breakeven,
  CI [43.9%, 62.3%], not significant; weekly Brier 0.252 over 119
  calls (prev week 0.299), not flagged. D1 baseline rule, 19 windows
  at 57.9%, not significant, weekly Brier 0.193 over 5 calls. Strategy
  lab: 74 trials, bar 4.38, 8 evaluated, none passed backtest, nothing
  waiting or changed.
- **Decision:** fix day (Fri) with nothing at fail or warn, so no code
  change.
- **Change:** none (log only).
- **Watch next:** the weekly retrain should run before the next report
  (last one 6.7 days ago); confirm the `retrain` check stays `ok`.
  Saturday 2026-12-19 is the improve day: H1 weekly Brier is 0.252,
  just above 0.25, so check it again before choosing between the
  shrinkage candidate from 2026-11-26 and the `build_strategy`
  non-numeric-param question from 2026-12-12.

## 2026-12-17 — Report clean, `h1.calibration_week` cleared (Brier 0.264); no code change
- **Report:** fetched at 06:31 UTC. Status `ok`, headline "Everything
  ran and nothing needs attention." No issues, `failing_jobs` empty,
  `recurring` empty, no notes. Live is `9795bb8`; `deploy.events[0]` is
  that log commit `deployed_docs`; no refusals or rollbacks. Digest
  `ok`: newest bar 35 minutes old, 25 awaiting their horizon, none
  overdue, last retrain 5.7 days ago, alerting configured. H1 baseline
  rule, `floor_failures` 0, 109 windows at 52.3% vs 51.67% breakeven,
  CI [43.0%, 61.4%], not significant; weekly Brier 0.264 over 119
  calls (prev week 0.270), no longer flagged;
  regularized+macro challenger Brier 0.2492 misses the 0.248 floor. D1
  baseline rule, 19 windows at 57.9%, not significant, weekly Brier
  0.193 over 5 calls; technical challenger 0.2613 misses the floor.
  Strategy lab: 74 trials, bar 4.38, 8 evaluated, none passed
  backtest, nothing waiting or changed.
- **Decision:** fix day (Thu) with nothing at fail or warn, so no code
  change. The baseline-rule calibration week that warned since
  2026-12-11 has cleared on its own as poor days rolled out of the
  window, consistent with it not being a code fault.
- **Change:** none (log only).
- **Watch next:** whether `h1.calibration_week` stays clear through
  Saturday 2026-12-19 (improve day). If the H1 weekly Brier is back
  ≥ 0.25 then, revisit the shrinkage candidate from
  2026-11-26; otherwise the `build_strategy` non-numeric-param question
  from 2026-12-12 remains open for that day.

## 2026-12-16 — `h1.calibration_week` back up to 0.286; no code change
- **Report:** fetched at 06:31 UTC. Status `warn`, one issue:
  `h1.calibration_week` (warn) — H1 weekly Brier 0.286 over 119 calls
  (0.277 yesterday; prev week 0.245), champion share 0%, so still the
  baseline rule's own score. `failing_jobs` empty, `recurring` empty,
  no notes. Live is `4408093`; `deploy.events[0]` is that log commit
  `deployed_docs`; no refusals or rollbacks. Digest `ok`: newest bar 35
  minutes old, 25 awaiting their horizon, none overdue, last retrain
  4.7 days ago, alerting configured. H1 baseline rule, `floor_failures`
  0, 108 windows at 51.9% vs 51.67% breakeven, CI [42.5%, 61.0%], not
  significant; regularized+macro challenger Brier 0.2492 misses the
  0.248 floor. D1 baseline rule, 19 windows at 52.6%, not significant,
  weekly Brier 0.201 over 4 calls (below the 20-call minimum);
  technical challenger 0.2613 misses the floor. Strategy lab: 74
  trials, bar 4.38, 8 evaluated, none passed backtest, nothing waiting
  or changed.
- **Decision:** fix day (Wed). The only warn is the same baseline-rule
  calibration week analysed since 2026-12-11; yesterday's easing did
  not continue (new resolved calls scored poorly too). Feed,
  resolutions and jobs are healthy and no code has deployed since the
  test-only `7d99408`. Not a code fault; baseline weights stay
  untouched. No code change.
- **Change:** none (log only).
- **Watch next:** whether `h1.calibration_week` clears by Saturday
  2026-12-19. If the baseline's weekly Brier is still ≥ 0.25 then,
  revisit the shrinkage candidate from 2026-11-26 on that improve day.
  The `build_strategy` non-numeric-param question from 2026-12-12 is
  still open for an improve day.

## 2026-12-15 — `h1.calibration_week` easing (Brier 0.277); no code change
- **Report:** fetched at 06:31 UTC. Status `warn`, one issue:
  `h1.calibration_week` (warn) — H1 weekly Brier 0.277 over 119 calls
  (0.289 yesterday; prev week 0.241), champion share 0%, so still the
  baseline rule's own score. `failing_jobs` empty, `recurring` empty.
  Live is `5a5fb6c`; `deploy.events[0]` is that log commit
  `deployed_docs`; no refusals or rollbacks. Digest `ok`: newest bar 35
  minutes old, 25 awaiting their horizon, none overdue, last retrain
  3.7 days ago, alerting configured. H1 baseline rule, `floor_failures`
  0, 107 windows at 53.3% vs 51.67% breakeven, CI [43.9%, 62.4%], not
  significant; regularized+macro challenger Brier 0.2492 misses the
  0.248 floor. D1 baseline rule, 19 windows at 57.9%, not significant,
  weekly Brier 0.201 over 4 calls (below the 20-call minimum);
  technical challenger 0.2613 misses the floor. Strategy lab: 74
  trials, bar 4.38, 8 evaluated, none passed backtest, nothing waiting
  or changed.
- **Decision:** fix day (Tue). The only warn is the same baseline-rule
  week analysed since 2026-12-11, and it is easing as the bad days roll
  out of the 7-day window. Feed, resolutions and jobs are healthy. Not
  a code fault; baseline weights stay untouched. No code change.
- **Change:** none (log only).
- **Watch next:** whether `h1.calibration_week` clears this week. If
  the baseline's weekly Brier is still ≥ 0.25 on Saturday 2026-12-19,
  revisit the shrinkage candidate from 2026-11-26 that day. The
  `build_strategy` non-numeric-param question from 2026-12-12 is still
  open for an improve day.

## 2026-12-14 — `h1.calibration_week` persists after Monday's open (Brier 0.289); no code change
- **Report:** fetched at 06:31 UTC. Status `warn`, one issue:
  `h1.calibration_week` (warn) — H1 weekly Brier 0.289 over 120 calls
  (prev week 0.228), champion share 0%, so still the baseline rule's
  own score. `failing_jobs` empty, `recurring` empty, no notes. Live is
  `f4b18bd`; `deploy.events[0]` is that log commit `deployed_docs`; no
  refusals or rollbacks. Digest `ok`: newest bar 35 minutes old, 11
  awaiting their horizon, none overdue, last retrain 2.7 days ago,
  alerting configured. H1 baseline rule, `floor_failures` 0, 106
  windows at 52.8% vs 51.67% breakeven, CI [43.4%, 62.1%], not
  significant; regularized+macro challenger Brier 0.2492 misses the
  0.248 floor. D1 baseline rule, 18 windows at 55.6%, not significant,
  weekly Brier 0.325 over 2 calls (below the 20-call minimum);
  technical challenger 0.2613 misses the floor. Strategy lab: 74
  trials, bar 4.38, 8 evaluated, none passed backtest, nothing waiting
  or changed.
- **Decision:** fix day (Mon). The market has reopened and the feed is
  live again (call count back up from 96 to 120). The warn is the same
  baseline-rule week analysed on 2026-12-11 to 2026-12-13. Feed,
  resolutions and jobs are healthy and nothing has been deployed since
  the test-only `7d99408`. Not a code fault, and the baseline weights
  stay untouched. No code change.
- **Change:** none (log only).
- **Watch next:** whether `h1.calibration_week` clears as last week's
  calls roll out of the 7-day window. If the baseline's weekly Brier
  is still ≥ 0.25 on Saturday 2026-12-19 (two full weeks), revisit
  the shrinkage candidate from 2026-11-26 that day. Also still open
  for an improve day: the `build_strategy` non-numeric-param question
  from 2026-12-12.

## 2026-12-13 — `h1.calibration_week` unchanged over the weekend (Brier 0.286); no code change
- **Report:** fetched at 06:31 UTC. Status `warn`, one issue:
  `h1.calibration_week` (warn) — H1 weekly Brier 0.286 over 96 calls
  (prev week 0.228), champion share 0%, so still the baseline rule's
  own score. `failing_jobs` empty, `recurring` empty, no notes. Live is
  `e5aeb41`; `deploy.events[0]` is that commit `deployed` (it carried
  `7d99408`, the strategy-registry tests); no refusals or rollbacks.
  Digest `ok`: market closed, latest real price 33 hours old, 27
  awaiting their horizon, none overdue, last retrain 1.7 days ago,
  alerting configured. H1 baseline rule, `floor_failures` 0, 105
  windows at 52.4% vs 51.67% breakeven, CI [42.9%, 61.7%], not
  significant; regularized+macro challenger Brier 0.2492 misses the
  0.248 floor. D1 baseline rule, 18 windows at 55.6%, not significant,
  weekly Brier 0.325 over 3 calls (below the 20-call minimum).
  Strategy lab: 74 trials, bar 4.38, 8 evaluated, none passed
  backtest, nothing waiting or changed.
- **Decision:** fix day (Sun). The one warn is the same baseline-rule
  week analysed on 2026-12-11 and 2026-12-12; the market has been
  closed since Friday, so no new evidence has arrived (the call count
  falls only as old calls leave the 7-day window). Feed, resolutions
  and jobs are healthy. Not a code fault; baseline weights stay
  untouched. No code change.
- **Change:** none (log only).
- **Watch next:** whether `h1.calibration_week` clears once the week
  rolls forward after Monday's open. If the baseline's weekly Brier
  stays ≥ 0.25 through next Saturday (two full weeks), revisit the
  shrinkage candidate from 2026-11-26 on that improve day. The
  `build_strategy` non-numeric-param question from 2026-12-12 is still
  open for an improve day.

## 2026-12-12 — Improve day: strategy-registry tests (65% → 100%); `h1.calibration_week` persists, no source change
- **Report:** fetched at 06:31 UTC. Status `warn`, one issue:
  `h1.calibration_week` (warn) — H1 weekly Brier 0.286 over 111 calls
  (0.299 yesterday; prev week 0.215), champion share 0%, so it is the
  baseline rule's own score. `failing_jobs` empty, `recurring` empty,
  no notes. Live is `805c71f`; `deploy.events[0]` is that log commit
  `deployed_docs`; no refusals or rollbacks. Digest `ok`: market
  closed, 27 awaiting their horizon, none overdue, last retrain 0.7
  days ago (weekly retrain ran), alerting configured. H1 baseline rule,
  `floor_failures` 0, 105 windows at 52.4% vs 51.67% breakeven, CI
  [42.9%, 61.7%], not significant; regularized+macro challenger Brier
  0.2492 misses the 0.248 floor, no champion. D1 baseline rule, 18
  windows at 55.6%, not significant, weekly Brier 0.325 over 4 calls
  (below the 20-call minimum); challenger 0.2650 misses the floor.
  Strategy lab: 74 trials, bar 4.38, 8 evaluated, none passed
  backtest, nothing waiting or changed.
- **Decision:** improve day (Sat). The warn is the same baseline-rule
  week analysed on 2026-12-11 (feed fresh, nothing overdue, no failing
  jobs, scoring chain unchanged), so there is no code fault to fix and
  the baseline weights stay untouched. Considered the standing
  shrinkage idea and declined it today: the weekly history alternates
  (0.276 → 0.231 → 0.205 → 0.286), which is about five independent days
  per week, not enough evidence to change the yardstick every model is
  measured against. Took the logged coverage candidate instead. No
  strategy-lab candidate this week.
- **Change:** `7d99408`. New
  `backend/tests/domain/backtest/test_strategy_registry.py` (10 tests):
  the catalogue the API lists, empty params equal the dataclass
  defaults for all three strategies, every documented param forwarded,
  JSON floats become exact Decimals, unknown params ignored, unknown
  name → `ValidationError(field="strategy")` chained from `KeyError`.
  Coverage 100%. Test only, no source change. ruff, mypy, full pytest
  (1574 passed) green.
- **Watch next:** confirm `7d99408` shows `deployed`. Whether
  `h1.calibration_week` clears next week; if the baseline's weekly
  Brier stays ≥ 0.25 for two full weeks running, revisit shrinkage
  as a candidate. Noticed, not acted on: a non-numeric param (e.g.
  `"fast_period": "abc"`) raises `ValueError`/`InvalidOperation` from
  `build_strategy`, not `ValidationError` — check how the backtest
  endpoint surfaces it before calling it a bug.

## 2026-12-11 — `h1.calibration_week` returned (Brier 0.299) on baseline-rule calls; no code change
- **Report:** fetched at 06:36 UTC. Status `warn`, one issue:
  `h1.calibration_week` (warn) — H1 weekly Brier 0.299 over 119 calls
  (0.269 yesterday; prev week 0.197), champion share 0%, so this is the
  baseline rule's own score. `failing_jobs` empty, `recurring` empty,
  no notes. Live is `854c878`; `deploy.events[0]` is that log commit
  `deployed_docs`; no refusals or rollbacks. Digest `ok`: newest bar 40
  minutes old, 26 awaiting their horizon, none overdue, last retrain
  6.8 days ago, alerting configured. H1 baseline rule, `floor_failures`
  0, 105 windows at 53.3% vs 51.67% breakeven, CI [43.8%, 62.6%], not
  significant; no champion (pruned+macro challenger 51.4% on the hours
  it acts, below the 52.05% spread floor). D1 baseline rule, 18 windows
  at 55.6%, not significant, weekly Brier 0.297 over 5 calls (below the
  20-call minimum); challenger 0.2650 misses the 0.248 floor. Strategy
  lab: 74 trials, bar 4.38, 8 evaluated, none passed backtest, nothing
  waiting or changed.
- **Decision:** fix day (Fri). The one warn is the issue the last three
  entries predicted. Checked for a data or job fault that could explain
  it: feed fresh, resolutions on time with none overdue, no failing
  jobs, no recurring warnings, no deploy since 2026-12-05 (and that one
  only added tests). The scoring chain (`p_up` → `outcome_of` →
  `_brier`) was verified on 2026-11-26 and is unchanged. A rule bounded
  to about 0.37–0.63 scoring 0.299 means its leans were wrong more
  often than right this week. That is the benchmark having a bad week,
  as on 2026-11-14 and 2026-11-28, not a code fault. Re-weighting the
  rule on one noisy week would be fitting to live data and would move
  the yardstick, so no code change.
- **Change:** none (log only).
- **Watch next:** H1 weekly Brier has been ≥ 0.25 for three days (0.246
  → 0.269 → 0.299). Tomorrow (Sat 2026-12-12) is the improve day. If the
  warn persists, still do not hand-tune the baseline weights. The
  candidate from 2026-11-26 still stands: evidence-backed, have live
  recalibration also shrink the baseline rule's stated probabilities.
  Otherwise the coverage candidate remains
  `domain/backtest/strategies/registry.py` (65%).

## 2026-12-10 — Report clean, H1 weekly Brier 0.269 (just under alarm); no code change
- **Report:** fetched at 06:36 UTC. Status `ok`, headline "Everything
  ran and nothing needs attention." `issues` empty, `failing_jobs`
  empty, `recurring` empty, no notes. Live is `c88987d`;
  `deploy.events[0]` is that commit `deployed_docs` (yesterday's log);
  no refusals or rollbacks. Digest `ok`: newest bar 40 minutes old, 25
  awaiting their horizon, none overdue, last retrain 5.8 days ago,
  alerting configured. H1 baseline rule, `floor_failures` 0, 104
  windows at 53.8% vs 51.67% breakeven, CI [44.3%, 63.1%], not
  significant; weekly Brier 0.269 over 119 calls (prev week 0.222). No
  champion (pruned+macro challenger 51.4% on the hours it acts, below
  the 52.05% spread floor). D1 baseline rule, 18 windows at 55.6%, not
  significant, weekly Brier 0.297 over 5 calls (prev 0.165; below the
  20-call minimum for an issue); challenger 0.2650 misses the 0.248
  floor. Strategy lab: 74 trials, bar 4.38, 8 evaluated, none passed
  backtest, nothing waiting or changed.
- **Decision:** fix day (Thu). No fail/warn issues, no failing jobs, no
  recurring errors, no regression. Checked why H1 Brier 0.269 raised no
  `h1.calibration_week`: `self_report.py` alarms at `_BRIER_ALARM` 0.27
  with at least 20 calls, so 0.2694 is just under by design — not a
  bug. No code change.
- **Change:** none (log only).
- **Watch next:** H1 weekly Brier now above coin-flip 0.25 (0.208 →
  0.228 → 0.240 → 0.246 → 0.269); `h1.calibration_week` is likely
  soon. It is the baseline rule's honest signal, not a code fault,
  unless a data or job problem explains it — check the feed and
  resolution checks if it fires. Next improve day is Saturday
  2026-12-12; coverage candidate remains
  `domain/backtest/strategies/registry.py` (65%).

## 2026-12-09 — Report clean, H1 weekly Brier 0.246; no code change
- **Report:** fetched at 06:36 UTC. Status `ok`, headline "Everything
  ran and nothing needs attention." `issues` empty, `failing_jobs`
  empty, `recurring` empty, no notes. Live is `a0246b0`;
  `deploy.events[0]` is that commit `deployed_docs` (yesterday's log);
  no refusals or rollbacks. Digest `ok`: newest bar 40 minutes old, 25
  awaiting their horizon, none overdue, last retrain 4.8 days ago,
  alerting configured. H1 baseline rule, `floor_failures` 0, 103
  windows at 53.4% vs 51.66% breakeven, CI [43.8%, 62.7%], not
  significant; weekly Brier 0.246 over 119 calls (prev week 0.241). No
  champion (pruned+macro challenger 51.4% on the hours it acts, below
  the 52.05% spread floor). D1 baseline rule, 18 windows at 55.6%, not
  significant, weekly Brier 0.290 over 4 calls (prev 0.165; 4-call
  sample, no issue raised); challenger 0.2650 misses the 0.248 floor.
  Strategy lab: 74 trials, bar 4.38, 8 evaluated, none passed
  backtest, nothing waiting or changed.
- **Decision:** fix day (Wed). No fail/warn issues, no failing jobs, no
  recurring errors, no regression. No code change.
- **Change:** none (log only).
- **Watch next:** H1 weekly Brier still creeping up (0.208 → 0.228 →
  0.240 → 0.246), now close to the coin-flip 0.25; expect
  `h1.calibration_week` if it crosses — that is the model's honest
  signal, not a code bug, unless a data or job fault explains it. D1
  weekly Brier 0.290 is on 4 calls only. Next improve day is Saturday
  2026-12-12; coverage candidate remains
  `domain/backtest/strategies/registry.py` (65%).

## 2026-12-08 — Report clean, H1 weekly Brier 0.240; no code change
- **Report:** fetched at 06:36 UTC. Status `ok`, headline "Everything
  ran and nothing needs attention." `issues` empty, `failing_jobs`
  empty, `recurring` empty, no notes. Live is `a06185e`;
  `deploy.events[0]` is that commit `deployed_docs` (yesterday's log);
  no refusals or rollbacks. Digest `ok`: newest bar 40 minutes old, 25
  awaiting their horizon, none overdue, last retrain 3.8 days ago,
  alerting configured. H1 baseline rule, `floor_failures` 0, 102
  windows at 52.9% vs 51.66% breakeven, CI [43.3%, 62.3%], not
  significant; weekly Brier 0.240 over 119 calls (prev week 0.256). No
  champion (pruned+macro challenger 51.4% on the hours it acts, below
  the 52.05% spread floor). D1 baseline rule, 18 windows at 55.6%, not
  significant, weekly Brier 0.249 over 4 calls (prev 0.198, small
  sample); challenger 0.2650 misses the 0.248 floor. Strategy lab: 74
  trials, bar 4.38, 8 evaluated, none passed backtest, nothing waiting
  or changed.
- **Decision:** fix day (Tue). No fail/warn issues, no failing jobs, no
  recurring errors, no regression. No code change.
- **Change:** none (log only).
- **Watch next:** H1 weekly Brier drifting up (0.208 → 0.228 → 0.240);
  still under the coin-flip 0.25 and no `h1.calibration_week` issue,
  but watch for it. Next improve day is Saturday 2026-12-12; coverage
  candidate remains `domain/backtest/strategies/registry.py` (65%).

## 2026-12-07 — Report clean, H1 weekly Brier 0.228; no code change
- **Report:** fetched at 06:36 UTC. Status `ok`, headline "Everything
  ran and nothing needs attention." `issues` empty, `failing_jobs`
  empty, `recurring` empty, no notes. Live is `ebd4107`;
  `deploy.events[0]` is that commit `deployed_docs` (yesterday's log);
  no refusals or rollbacks. Digest `ok`: market reopened as expected
  (newest bar 40 minutes old), 11 awaiting their horizon, none overdue,
  last retrain 2.8 days ago, alerting configured. H1 baseline rule,
  `floor_failures` 0, 101 windows at 54.5% vs 51.66% breakeven, CI
  [44.8%, 63.8%], not significant; weekly Brier 0.228 over 120 calls
  (prev week 0.258). No champion (pruned+macro challenger 51.4% on the
  hours it acts, below the 52.05% spread floor). D1 baseline rule, 17
  windows at 58.8%, not significant, weekly Brier 0.160 over 2 calls;
  challenger 0.2650 misses the 0.248 floor. Strategy lab: 74 trials,
  bar 4.38, 8 evaluated, none passed backtest, nothing waiting or
  changed.
- **Decision:** fix day (Mon). No fail/warn issues, no failing jobs, no
  recurring errors, no regression. No code change.
- **Change:** none (log only).
- **Watch next:** feed freshness through the trading week. Next improve
  day is Saturday 2026-12-12; coverage candidate remains
  `domain/backtest/strategies/registry.py` (65%).

## 2026-12-06 — Report clean, H1 weekly Brier 0.208; no code change
- **Report:** fetched at 06:36 UTC. Status `ok`, headline "Everything
  ran and nothing needs attention." `issues` empty, `failing_jobs`
  empty, `recurring` empty, no notes. Live is `eb57b25`;
  `deploy.events[0]` is that commit `deployed` (yesterday's
  `abdcca1` test addition plus log), as yesterday's watch item
  expected; no refusals or rollbacks. Digest `ok`: market closed
  (latest price 33 h old), 27 awaiting their horizon, none overdue,
  last retrain 1.8 days ago, alerting configured. H1 baseline rule,
  `floor_failures` 0, 100 windows at 53.0% vs 51.66% breakeven, CI
  [43.3%, 62.5%], not significant; weekly Brier 0.208 over 96 calls
  (prev week 0.258). No champion (pruned+macro challenger 51.4% on the
  hours it acts, below the 52.05% spread floor). D1 baseline rule, 17
  windows at 58.8%, not significant, weekly Brier 0.160 over 3 calls;
  challenger 0.2660 misses the 0.248 floor. Strategy lab: 74 trials,
  bar 4.38, 8 evaluated, none passed backtest, nothing waiting or
  changed.
- **Decision:** fix day (Sun). No fail/warn issues, no failing jobs, no
  recurring errors, no regression from `abdcca1`. No code change.
- **Change:** none (log only).
- **Watch next:** market reopens Sunday evening; the feed check should
  show fresh bars by the next report. Next improve day is Saturday
  2026-12-12; coverage candidate remains
  `domain/backtest/strategies/registry.py` (65%).

## 2026-12-05 — Improve day: RSI-reversion strategy tests (38% → 97%)
- **Report:** fetched at 06:36 UTC. Status `ok`, headline "Everything
  ran and nothing needs attention." `issues` empty, `failing_jobs`
  empty, `recurring` empty, no notes. Live is `39fd75a`;
  `deploy.events[0]` is that log-only commit `deployed_docs`; no
  refusals or rollbacks. Digest `ok`: market closed, 27 awaiting their
  horizon, none overdue, last retrain 0.8 days ago (the weekly retrain
  ran, as yesterday's watch item expected), alerting configured. H1
  baseline rule, 100 windows at 53.0% vs 51.66% breakeven, CI [43.3%,
  62.5%], not significant; weekly Brier 0.205 over 111 calls (prev week
  0.270). No champion (pruned+macro challenger hits 51.4% on the hours
  it acts, below the 52.05% spread floor). D1 baseline rule, 17 windows
  at 58.8%, not significant, weekly Brier 0.160 over 4 calls; challenger
  0.2660 misses the 0.248 floor. Strategy lab: 74 trials, bar 4.38, 8
  evaluated, none passed backtest, nothing waiting or changed.
- **Decision:** improve day (Sat), nothing to fix. Checked the two
  coverage candidates: `domain/alerts/event_freeze.py` is already at
  100% (pinned by `20ca371`; the carried-forward note was stale).
  `domain/backtest/strategies/rsi_reversion.py` was at 38% with `on_bar`
  wholly untested, so that is today's one improvement. No strategy-lab
  candidate this week.
- **Change:** `abdcca1`. New
  `backend/tests/domain/backtest/test_rsi_reversion.py` (9 tests):
  warm-up guard, one-position rule, oversold long / overbought short /
  neutral, ATR stop and 2R target, risk sizing (0.25 lots), min-lot
  skip, zero-ATR guard, end-to-end engine run. Coverage 97%. Test only,
  no source change. ruff, mypy, full pytest (1564 passed) green.
- **Watch next:** confirm `abdcca1` shows `deployed` in
  `deploy.events`. Remaining low-coverage spot noticed:
  `domain/backtest/strategies/registry.py` (65%) for a later improve
  day.

## 2026-12-04 — Report clean, H1 weekly Brier 0.197; no code change
- **Report:** fetched at 06:36 UTC. Status `ok`, headline "Everything
  ran and nothing needs attention." `issues` empty, `failing_jobs`
  empty, `recurring` empty, no notes. Live is `366309c`;
  `deploy.events[0]` is that log-only commit `deployed_docs`; no
  refusals or rollbacks. Digest `ok`: newest bar 40 min old, 26
  awaiting their horizon, none overdue, last retrain 6.8 days ago,
  alerting configured. H1 baseline rule, `floor_failures` 0, 100
  windows at 54.0% vs 51.66% breakeven, CI [44.3%, 63.4%], not
  significant; weekly Brier 0.197 over 119 calls (prev week 0.278),
  improving. No champion (technical+macro+htf challenger Brier 0.2493
  misses the 0.248 floor). D1 baseline rule, 17 windows at 58.8%, not
  significant, weekly Brier 0.165 over 5 calls; challenger 0.2660
  misses the floor. Strategy lab: 74 trials, bar 4.38, 8 evaluated,
  none passed backtest, nothing waiting or changed.
- **Decision:** fix day (Fri). No fail/warn issues, no failing jobs, no
  recurring errors, no regression. No code change.
- **Change:** none (log only).
- **Watch next:** last retrain is 6.8 days old; the weekly retrain
  should run before the next report (the `retrain` check only warns past
  twice the interval, per `application/health/digest.py`). Saturday
  2026-12-05 is the improve day; coverage candidates remain
  `domain/alerts/event_freeze.py` (37%) and
  `domain/backtest/strategies/rsi_reversion.py` (38%).

## 2026-12-03 — Report clean, H1 weekly Brier 0.222; no code change
- **Report:** fetched at 06:37 UTC. Status `ok`, headline "Everything
  ran and nothing needs attention." `issues` empty, `failing_jobs`
  empty, `recurring` empty, no notes. Live is `eb7195c`;
  `deploy.events[0]` is that log-only commit `deployed_docs`; no
  refusals or rollbacks. Digest `ok`: newest bar 40 min old, 25
  awaiting their horizon, none overdue, last retrain 5.8 days ago,
  alerting configured. H1 baseline rule, `floor_failures` 0, 99 windows
  at 53.5% vs 51.66% breakeven, CI [43.8%, 63.0%], not significant;
  weekly Brier 0.222 over 119 calls (prev week 0.280), improving. No
  champion (technical+macro+htf challenger Brier 0.2493 misses the 0.248
  floor). D1 baseline rule, 17 windows at 58.8%, not significant, weekly
  Brier 0.165 over 5 calls; challenger 0.2660 misses the floor. Strategy
  lab: 74 trials, bar 4.38, 8 evaluated, none passed backtest, nothing
  waiting or changed.
- **Decision:** fix day (Thu). No fail/warn issues, no failing jobs, no
  recurring errors, no regression. No code change.
- **Change:** none (log only).
- **Watch next:** last retrain is 5.8 days old — confirm the weekly
  retrain runs and the `retrain` check stays `ok`. Saturday 2026-12-05
  coverage candidates remain `domain/alerts/event_freeze.py` (37%) and
  `domain/backtest/strategies/rsi_reversion.py` (38%).

## 2026-12-02 — Report clean, H1 weekly Brier 0.241; no code change
- **Report:** fetched at 06:37 UTC. Status `ok`, headline "Everything
  ran and nothing needs attention." `issues` empty, `failing_jobs`
  empty, `recurring` empty, no notes. Live is `9374fec`;
  `deploy.events[0]` is that log-only commit `deployed_docs`; no
  refusals or rollbacks. Digest `ok`: newest bar 40 min old, 25
  awaiting their horizon, none overdue, last retrain 4.8 days ago,
  alerting configured. H1 baseline rule, `floor_failures` 0, 98 windows
  at 53.1% vs 51.66% breakeven, CI [43.3%, 62.6%], not significant;
  weekly Brier 0.241 over 119 calls (prev week 0.260), improving. No
  champion (technical+macro+htf challenger still misses the floors).
  D1 baseline rule, 17 windows at 58.8%, not significant, weekly Brier
  0.166 over 4 calls; challenger 0.2660 misses the floor. Strategy lab:
  74 trials, bar 4.38, 8 candidates all `rejected`, no
  `definition_changed`.
- **Decision:** fix day (Wed). No fail/warn issues, no failing jobs, no
  recurring errors, no regression. No code change.
- **Change:** none (log only).
- **Watch next:** H1 weekly Brier has fallen below the prior week, so
  the `h1.calibration_week` concern is receding; drop the baseline
  shrinkage idea unless the warn returns. Saturday 2026-12-05 coverage
  candidates remain `domain/alerts/event_freeze.py` (37%) and
  `domain/backtest/strategies/rsi_reversion.py` (38%).

## 2026-12-01 — Report clean, H1 weekly Brier 0.257; no code change
- **Report:** fetched at 06:37 UTC. Status `ok`, headline "Everything
  ran and nothing needs attention." `issues` empty, `failing_jobs`
  empty, `recurring` empty, no notes. Live is `3528e93`;
  `deploy.events[0]` is that log-only commit `deployed_docs`; no
  refusals or rollbacks. Digest `ok`: newest bar 40 min old, 25
  awaiting their horizon, none overdue, last retrain 3.8 days ago,
  alerting configured. H1 baseline rule, `floor_failures` 0, 97 windows
  at 52.6% vs 51.66% breakeven, CI [42.7%, 62.2%], not significant;
  weekly Brier 0.257 over 119 calls (prev week 0.247), no
  calibration-week issue. Challenger (technical+macro+htf) Brier 0.2493
  still misses the 0.248 floor, no champion. D1 baseline rule, 17
  windows at 58.8%, not significant, weekly Brier 0.207 over 4 calls;
  challenger 0.2660 misses the floor. Strategy lab: 74 trials, bar
  4.38, 8 evaluated, none passed backtest, nothing waiting or changed.
- **Decision:** fix day (Tue). No fail/warn issues, no failing jobs, no
  recurring errors, no regression. No code change.
- **Change:** none (log only).
- **Watch next:** whether `h1.calibration_week` returns (weekly Brier
  0.257 is still above the prior week's 0.247). Saturday 2026-12-05
  coverage candidates remain `domain/alerts/event_freeze.py` (37%) and
  `domain/backtest/strategies/rsi_reversion.py` (38%); the baseline
  shrinkage idea from 2026-11-26 only if the warn recurs through the
  week.

## 2026-11-30 — Report clean, `h1.calibration_week` cleared (Brier 0.258); no code change
- **Report:** fetched at 06:37 UTC. Status `ok`, headline "Everything
  ran and nothing needs attention." `issues` empty, `failing_jobs`
  empty, `recurring` empty, no notes. Live is `849ca35`;
  `deploy.events[0]` is that log-only commit `deployed_docs`; no
  refusals or rollbacks. Digest `ok`: newest bar 40 min old, 11
  awaiting their horizon, none overdue, last retrain 2.8 days ago,
  alerting configured. H1 baseline rule, `floor_failures` 0, 96 windows
  at 53.1% vs 51.66% breakeven, CI [43.2%, 62.8%], not significant;
  weekly Brier 0.258 over 120 calls (prev week 0.244) — below the
  calibration-week threshold now that Monday's window rolled forward.
  Challenger (technical+macro+htf) Brier 0.2493 still misses the 0.248
  floor, no champion. D1 baseline rule, 16 windows at 56.2%, not
  significant, weekly Brier 0.255 over 2 calls; challenger 0.2660 misses
  the floor. Strategy lab: 74 trials, bar 4.38, 8 evaluated, none
  passed backtest, nothing waiting or changed.
- **Decision:** fix day (Mon). No fail/warn issues, no failing jobs, no
  recurring errors, no regression. No code change.
- **Change:** none (log only).
- **Watch next:** whether `h1.calibration_week` returns as the week's
  calls accumulate (weekly Brier 0.258 is still above the prior week's
  0.244). Saturday 2026-12-05 coverage candidates remain
  `domain/alerts/event_freeze.py` (37%) and
  `domain/backtest/strategies/rsi_reversion.py` (38%); the baseline
  shrinkage idea from 2026-11-26 only if the warn recurs through the
  week.

## 2026-11-29 — `h1.calibration_week` persists (Brier 0.276); baseline-rule week, no code change
- **Report:** fetched at 06:37 UTC. Status `warn`, one issue:
  `h1.calibration_week` (warn) — H1 weekly Brier 0.276 over 96 calls
  (0.276 yesterday; prev week 0.244), champion share 0%, so still the
  baseline rule's own score. No `failing_jobs`, `recurring` empty, no
  notes. Live is `d7ffc95`; `deploy.events[0]` is that commit
  `deployed` (includes `e9b41d6`, the alert tests); no refusals or
  rollbacks. Digest `ok`: market closed, 27 awaiting their horizon,
  none overdue, last retrain 1.8 days ago, alerting configured. H1
  baseline rule, `floor_failures` 0, 95 windows at 52.6% vs 51.66%
  breakeven, not significant; the weekly retrain's challenger
  (technical+macro+htf) has Brier 0.2493, missing the 0.248 floor, so
  no champion. D1 baseline rule, 16 windows at 56.2%, not significant,
  weekly Brier 0.232 over 3 calls; challenger Brier 0.2611 misses the
  floor. Strategy lab: 74 trials, bar 4.38, all 8 rejected, nothing
  waiting or changed.
- **Decision:** fix day (Sun). The only issue is the one whose scoring
  chain was verified on 2026-11-26; the figure is flat and the
  independent record is above breakeven (not significant). The market
  is closed, so no new calls arrive until Monday. Not a code fault, and
  re-weighting the benchmark rule on live data would move the
  yardstick. No code change.
- **Change:** none (log only).
- **Watch next:** whether `h1.calibration_week` clears once Monday's
  calls roll the week window forward. If the baseline rule's weekly
  Brier stays at or above 0.25 through next week, Saturday 2026-12-05
  may consider the evidence-backed candidate noted on 2026-11-26 (live
  shrinkage of the baseline rule's stated probabilities); never
  hand-tune its weights. Coverage candidates for that day:
  `domain/alerts/event_freeze.py` (37%),
  `domain/backtest/strategies/rsi_reversion.py` (38%).

## 2026-11-28 — Improve day: tests for price-alert evaluation and alert validation
- **Report:** fetched at 06:36 UTC. Status `warn`, one issue:
  `h1.calibration_week` (warn) — H1 weekly Brier 0.276 over 111 calls
  (0.277 yesterday), the baseline rule's own score as examined on
  2026-11-26. No `failing_jobs`, `recurring` empty. Live is `5817b99`;
  `deploy.events[0]` is that log commit `deployed_docs`; no refusals or
  rollbacks. Digest `ok`: market closed, 27 awaiting their horizon, none
  overdue, last retrain 0.8 days ago (the weekly retrain ran), alerting
  configured; H1 independent record 95 windows at 52.6% vs 51.66%
  breakeven, not significant. Strategy lab: 74 trials, bar 4.38, all 8
  rejected, nothing waiting or changed.
- **Decision:** improve day (Sat). The only warn has a flat figure and no
  new evidence of a code fault, so no fix. Week's one improvement: test
  coverage for `domain/alerts/evaluation.py` (36%), the carried
  candidate. That code decides when `AlertService` fires a price alert
  and had no direct test. No strategy-lab candidate this week.
- **Change:** `e9b41d6`. New test file `backend/tests/domain/test_alerts.py`
  (17 tests): above/below thresholds including the inclusive boundary,
  non-price kinds and missing levels never fire, and `Alert` validation
  (blank label, missing symbol, non-positive level, missing model name).
  No source changes. `evaluation.py` and `alert.py` now 100%. ruff,
  mypy and 1555 tests pass. Frontend untouched.
- **Watch next:** confirm `e9b41d6` shows as `deployed` in
  `deploy.events`. Watch whether `h1.calibration_week` clears now that
  the new week's calls come in. Next coverage candidates:
  `domain/alerts/event_freeze.py` (37%),
  `domain/backtest/strategies/rsi_reversion.py` (38%). Note for later
  runs: the default `python3` here is 3.11, so build the venv with
  `python3.12`, and the checkout may start with HEAD detached, so push
  with `git checkout -B main` after checking it is a fast-forward.

## 2026-11-27 — `h1.calibration_week` persists (Brier 0.277); same baseline-rule week, no code change
- **Report:** fetched at 06:36 UTC. Status `warn`, one issue:
  `h1.calibration_week` (warn) — H1 weekly Brier 0.277 over 119 calls
  (0.279 yesterday; prev week 0.223), champion share 0%, so still the
  baseline rule's own score. No `failing_jobs`, `recurring` empty, no
  notes. Live is `f2f8f8a`; `deploy.events[0]` is that log commit
  `deployed_docs` on 2026-11-26; no refusals or rollbacks. Digest `ok`:
  newest bar 40 min old, 26 awaiting their horizon, none overdue, last
  retrain 6.8 days ago, alerting configured. H1 baseline rule,
  `floor_failures` 0, 95 windows at 50.5% vs 51.66% breakeven, not
  significant; decision unchanged (challenger pruned+macro hit rate
  48.7% < 52.03%). D1 baseline rule, 16 windows at 56.2%, not
  significant, weekly Brier 0.203 over 5 calls; challenger Brier 0.2611
  still misses the 0.248 floor. Strategy lab: 74 trials, bar 4.38, all 8
  rejected, nothing waiting or changed.
- **Decision:** fix day (Fri). The only issue is the same one examined
  yesterday, where the scoring chain was verified correct; the figure is
  flat (0.279 → 0.277) and the independent record ticked up (50.0% →
  50.5%). It is the benchmark rule's bad week, not a code fault, and
  re-weighting it on live data would move the yardstick. No code change.
- **Change:** none (log only).
- **Watch next:** Saturday 2026-11-28 is the improve day. If
  `h1.calibration_week` is still raised, that is a warn and the run must
  look at it first; it is not a code fault unless new evidence appears.
  Otherwise improve-day coverage candidates unchanged:
  `domain/alerts/evaluation.py` (36%),
  `domain/backtest/strategies/rsi_reversion.py` (38%). Last retrain is
  6.8 days old — check that the weekly retrain ran (digest `retrain`).

## 2026-11-26 — `h1.calibration_week` back on baseline-rule calls (Brier 0.279); scoring checked, no code change
- **Report:** fetched at 06:36 UTC. Status `warn`, one issue:
  `h1.calibration_week` (warn) — H1 weekly Brier 0.279 over 119 calls
  (0.260 yesterday; prev week 0.205), champion share 0%, so this is the
  baseline rule's own score. No `failing_jobs`, `recurring` empty, no
  notes. Live is `ea26649`; `deploy.events[0]` is that log commit
  `deployed_docs` on 2026-11-25; no refusals or rollbacks. Digest `ok`:
  newest bar 40 min old, 25 awaiting their horizon, none overdue, last
  retrain 5.8 days ago, alerting configured. H1 baseline rule,
  `floor_failures` 0, 94 windows at 50.0% vs 51.66% breakeven, not
  significant; decision unchanged (challenger pruned+macro misses the
  floors). D1 baseline rule, 16 windows at 56.2%, not significant,
  weekly Brier 0.203 over 5 calls; challenger Brier 0.2611 still misses
  the 0.248 floor. Strategy lab: 74 trials, bar 4.38, all 8 rejected,
  nothing waiting or changed.
- **Decision:** fix day (Thu). Followed the standing watch item and
  checked how the baseline rule's probabilities are scored: the rule
  stores its raw `p_up` (bounded to about 0.37–0.63), `outcome_of`
  grades 1 only when the horizon close is above the as-of close, and
  `_brier` compares the two directly — the chain is correct. A 0.279
  Brier from a rule that never strays past 0.63 means its leans were
  wrong more often than right this week (roughly 40% of the 119 hourly
  calls, which overlap into only about five independent days); the
  independent record slipped from 51.6% to 50.0%. That is the
  benchmark rule having a bad week, not a code fault. Re-weighting the
  rule on one noisy week would be fitting to live data and would move
  the yardstick every model is measured against, so no code change.
- **Change:** none (log only).
- **Watch next:** whether `h1.calibration_week` persists past the
  weekend. If the baseline rule's weekly Brier stays at or above 0.25
  for a second full week, Saturday's improve day could consider (as a
  candidate, evidence-backed) whether live recalibration should also
  shrink the baseline rule's stated probabilities; do not hand-tune the
  rule's weights. Saturday 2026-11-28 improve-day coverage candidates
  unchanged: `domain/alerts/evaluation.py` (36%),
  `domain/backtest/strategies/rsi_reversion.py` (38%).

## 2026-11-25 — Report clean, H1 weekly Brier 0.260; no code change
- **Report:** fetched at 06:36 UTC. Status `ok`, no issues, no
  `failing_jobs`, `recurring` empty, no notes. Live is `384fca6`;
  `deploy.events[0]` is that log commit `deployed_docs` on 2026-11-24;
  no refusals or rollbacks. Digest `ok`: newest bar 40 min old, 25
  awaiting their horizon, none overdue, last retrain 4.8 days ago,
  alerting configured. H1 baseline rule, `floor_failures` 0, weekly
  Brier 0.260 over 119 calls (prev week 0.238), 93 windows at 51.6% vs
  51.66% breakeven, not significant; decision unchanged (challenger
  hit rate 48.7% < 52.03%). D1 baseline rule, 16 windows at 62.5%, not
  significant, weekly Brier 0.172 over 4 calls; challenger Brier
  0.2611 still misses the 0.248 floor. Strategy lab: 74 trials, bar
  4.38, all 8 rejected, nothing waiting or changed.
- **Decision:** fix day (Wed). Nothing at fail or warn. No code change.
- **Change:** none (log only).
- **Watch next:** H1 weekly Brier drifted up to 0.260 (from 0.247
  yesterday) — still the baseline rule, no issue raised; note only.
  Next improve day (Sat 2026-11-28) candidates unchanged:
  `domain/alerts/evaluation.py` (36%),
  `domain/backtest/strategies/rsi_reversion.py` (38%).

## 2026-11-24 — Report clean, H1 weekly Brier 0.247; no code change
- **Report:** fetched at 06:37 UTC. Status `ok`, no issues, no
  `failing_jobs`, `recurring` empty. Live is `8a30e0f`;
  `deploy.events[0]` is that log commit `deployed_docs` on 2026-11-23;
  no refusals or rollbacks. Digest `ok`: newest bar 40 min old, 25
  awaiting their horizon, none overdue, last retrain 3.8 days ago,
  alerting configured. H1 baseline rule, `floor_failures` 0, weekly
  Brier 0.247 over 119 calls (prev week 0.257), 92 windows at 52.2% vs
  51.66% breakeven, not significant; decision unchanged (challenger
  hit rate 48.7% < 52.03%). D1 baseline rule, 16 windows at 62.5%, not
  significant, weekly Brier 0.166 over 4 calls; challenger Brier
  0.2611 still misses the 0.248 floor. Strategy lab: 74 trials, bar
  4.38, all 8 rejected, nothing waiting or changed.
- **Decision:** fix day (Tue). Nothing at fail or warn. No code change.
- **Change:** none (log only).
- **Watch next:** routine. Next improve day (Sat 2026-11-28)
  candidates: `domain/alerts/evaluation.py` (36%),
  `domain/backtest/strategies/rsi_reversion.py` (38%).

## 2026-11-23 — Report clean, feed fresh after weekend; no code change
- **Report:** fetched at 06:36 UTC. Status `ok`, no issues, no
  `failing_jobs`, `recurring` empty. Live is `46a2057`;
  `deploy.events[0]` is that log commit `deployed_docs` on 2026-11-22;
  no refusals or rollbacks. Digest `ok`: newest bar 40 min old (the
  market reopened and bars are flowing, answering yesterday's watch
  item), 11 awaiting their horizon, none overdue, last retrain 2.8
  days ago, alerting configured. H1 baseline rule, `floor_failures` 0,
  weekly Brier 0.244 over 120 calls (prev week 0.281), 91 windows at
  51.6% vs 51.66% breakeven, not significant; decision unchanged
  (challenger hit rate 48.7% < 52.03%). D1 baseline rule, 15 windows
  at 60.0%, not significant, weekly Brier 0.160 over 2 calls; decision
  text now quotes challenger Brier 0.2611 (was 0.2574), still missing
  the 0.248 floor. Strategy lab: 74 trials, bar 4.38, all 8 rejected,
  nothing waiting or changed.
- **Decision:** fix day (Mon). Nothing at fail or warn. No code change.
- **Change:** none (log only).
- **Watch next:** routine. Next improve day (Sat 2026-11-28)
  candidates: `domain/alerts/evaluation.py` (36%),
  `domain/backtest/strategies/rsi_reversion.py` (38%).

## 2026-11-22 — Report clean, `20ca371` deployed; no code change
- **Report:** fetched at 06:36 UTC. Status `ok`, no issues, no
  `failing_jobs`, `recurring` empty. Live is `9e13c99`;
  `deploy.events[0]` is `deployed` on 2026-11-21 (the event-freeze
  tests `20ca371` plus its log commit), answering yesterday's watch
  item; no refusals or rollbacks. Digest `ok`: market closed, latest
  real price 33 h old, 27 awaiting their horizon, none overdue, last
  retrain 1.8 days ago, alerting configured. H1 baseline rule,
  `floor_failures` 0, weekly Brier 0.235 over 96 calls (prev week
  0.281), 90 windows at 51.1% vs 51.66% breakeven, not significant.
  D1 baseline rule, 15 windows at 60.0%, not significant, weekly Brier
  0.160 over 3 calls. Last decisions unchanged (H1 challenger hit rate
  48.7% < 52.03%; D1 challenger Brier 0.2574 misses the 0.248 floor).
  Strategy lab: 74 trials, bar 4.38, all 8 rejected, nothing waiting
  or changed.
- **Decision:** fix day (Sun). Nothing at fail or warn. No code change.
- **Change:** none (log only).
- **Watch next:** the market reopens tonight; tomorrow's feed check
  should show fresh bars. Next improve day (Sat 2026-11-28) candidates
  from last week's coverage note: `domain/alerts/evaluation.py` (36%),
  `domain/backtest/strategies/rsi_reversion.py` (38%).

## 2026-11-21 — Event-freeze evaluator pinned by behaviour tests
- **Report:** fetched at 06:36 UTC. Status `ok`, no issues, no
  `failing_jobs`, `recurring` empty. Live is `85e8a71`;
  `deploy.events[0]` is that log commit `deployed_docs` on 2026-11-20;
  no refusals or rollbacks. Digest `ok`: market closed, 27 awaiting
  their horizon, none overdue, **last retrain 0.8 days ago** (the
  weekly retrain fired, answering yesterday's watch item), alerting
  configured. H1 baseline rule, weekly Brier 0.231 over 110 calls
  (prev week 0.284), 90 windows at 51.1% vs 51.66% breakeven, not
  significant; new decision: challenger (pruned+macro) hit rate 48.7%
  below the 52.03% needed. D1 baseline rule, 15 windows at 60.0%, not
  significant, weekly Brier 0.178; challenger Brier 0.2574 misses the
  0.248 floor. Strategy lab: 74 trials, bar 4.38, all 8 rejected,
  nothing waiting or changed.
- **Decision:** improve day (Sat). Nothing to fix. A coverage run showed
  `domain/alerts/event_freeze.py` at 37% with no direct test, though the
  new-trade form's freeze check (`api/v1/alerts.py`) relies on it — the
  top improve priority (untested code path). No strategy candidate this
  week; one improvement per run.
- **Change:** `20ca371` — new `backend/tests/domain/test_event_freeze.py`
  (11 tests; module coverage 37% → 100%): inclusive window edges and
  custom widths, impact floor, unclassified and hype news ignored, soft
  below 0.85 vs hard block at 0.85, calendar HIGH blocks / MEDIUM under
  the default floor, worst item reported while all are counted. Tests
  only, no source change. Gates: ruff, mypy, pytest 1538 passed.
  Note for future runs: the checkout is a detached HEAD, so push with
  `git push origin HEAD:main` (plain `git push origin main` pushes a
  stale local branch and is rejected).
- **Watch next:** `deploy.events[0]` should show `20ca371` deployed.
  Other low-coverage pure domain modules if a later improve day wants
  one: `domain/backtest/strategies/rsi_reversion.py` (38%),
  `domain/alerts/evaluation.py` (36%).

## 2026-11-20 — Report clean, H1 weekly Brier 0.222; no code change
- **Report:** fetched at 06:36 UTC. Status `ok`, no issues, no
  `failing_jobs`, `recurring` empty. Live is `3197cae`;
  `deploy.events[0]` is that log commit `deployed_docs` on 2026-11-19;
  no refusals or rollbacks. Digest `ok`: newest bar 40 min old, 26
  awaiting their horizon, none overdue, last retrain 6.9 days ago,
  alerting configured. H1 lane `baseline rule`, `floor_failures` 0,
  weekly Brier 0.222 over 118 calls (0.206 yesterday; prev week
  0.292), champion share 0% as expected; 90 windows at 52.2% vs
  51.66% breakeven, not significant. D1 baseline rule, 15 windows at
  60.0%, not significant, weekly Brier 0.188 over 5 calls. Last
  decisions unchanged (H1 challenger Brier 0.2794, D1 challenger
  0.2574, both miss the 0.248 coin-flip floor). Strategy lab: 74
  trials, bar 4.38, all 8 rejected, nothing waiting or changed.
- **Decision:** fix day (Fri). Nothing at fail or warn. No code change.
- **Change:** none (log only).
- **Watch next:** the weekly retrain has still not fired (6.9 days,
  same decision reasons as last week). If tomorrow's digest shows the
  retrain check at warn, or the last retrain passes ~8 days with no
  new decision text, investigate the retrain job and its schedule.
  Tomorrow (Sat 2026-11-21) is the improve day.

## 2026-11-19 — Report clean, H1 weekly Brier 0.206 as champion calls age out; no code change
- **Report:** fetched at 06:36 UTC. Status `ok`, no issues, no
  `failing_jobs`, `recurring` empty. Live is `7b248d4`;
  `deploy.events[0]` is that log commit `deployed_docs` on 2026-11-18;
  no refusals or rollbacks. Digest `ok`: newest bar 40 min old, 25
  awaiting their horizon, none overdue, last retrain 5.9 days ago,
  alerting configured. H1 lane `baseline rule`, `floor_failures` 0,
  weekly Brier 0.206 over 118 calls (0.238 yesterday; prev week
  0.283), champion share 4% (25% yesterday); 89 windows at 52.8% vs
  51.66% breakeven, not significant. D1 baseline rule, 15 windows at
  60.0%, not significant, weekly Brier 0.188 over 5 calls. Last
  decisions unchanged (H1 challenger Brier 0.2794, D1 challenger
  0.2574, both miss the 0.248 coin-flip floor). Strategy lab: 74
  trials, bar 4.38, all 8 rejected, nothing waiting or changed.
- **Decision:** fix day (Thu). Nothing at fail or warn. No code change.
- **Change:** none (log only).
- **Watch next:** champion share should be 0 tomorrow; the baseline
  rule's weekly Brier (now 0.206) answers yesterday's question about
  how it scores — no sign of `h1.calibration_week` returning. Last
  retrain 5.9 days ago: the weekly retrain should fire within about a
  day; if the digest's retrain check warns, look at the retrain job.
  Saturday 2026-11-21 is the next improve day.

## 2026-11-18 — Report clean, H1 weekly Brier down to 0.238; no code change
- **Report:** fetched at 06:36 UTC. Status `ok`, no issues, no
  `failing_jobs`, `recurring` empty. Live is `0bf575e`;
  `deploy.events[0]` is that log commit `deployed_docs` on 2026-11-17;
  no refusals or rollbacks. Digest `ok`: newest bar 40 min old, 25
  awaiting their horizon, none overdue, last retrain 4.9 days ago,
  alerting configured. H1 lane `baseline rule`, `floor_failures` 0,
  weekly Brier 0.238 over 118 calls (0.257 yesterday; prev week
  0.293), champion share 25% (46% yesterday); 88 windows at 52.3% vs
  51.66% breakeven, not significant. D1 baseline rule, 15 windows at
  60.0%, not significant, weekly Brier 0.195 over 4 calls. Last
  decisions unchanged (H1 challenger Brier 0.2794, D1 challenger
  0.2574, both miss the 0.248 coin-flip floor). Strategy lab: 74
  trials, bar 4.38, all 8 rejected, nothing waiting or changed.
- **Decision:** fix day (Wed). Nothing at fail or warn. No code change.
- **Change:** none (log only).
- **Watch next:** champion share is still 25%, slower to fall than
  yesterday's estimate; it should reach 0 within about two days. If
  `h1.calibration_week` returns once the window is all baseline-rule
  calls, check how the baseline rule's probabilities are scored. Last
  retrain 4.9 days ago: confirm the weekly retrain fires before the
  digest's retrain check would warn. Saturday 2026-11-21 is the next
  improve day.

## 2026-11-17 — Report clean: `h1.calibration_week` cleared (weekly Brier 0.257); no code change
- **Report:** fetched at 06:36 UTC. Status `ok`, no issues, no
  `failing_jobs`, `recurring` empty. Live is `ce99212`;
  `deploy.events[0]` is that log commit `deployed_docs` on 2026-11-16;
  no refusals or rollbacks. Digest `ok`: newest bar 40 min old, 25
  awaiting their horizon, none overdue, last retrain 3.9 days ago,
  alerting configured. H1 lane `baseline rule`, `floor_failures` 0,
  weekly Brier 0.257 over 125 calls (0.281 yesterday; prev week
  0.279), champion share 46%; 87 windows at 51.7% vs 51.66% breakeven,
  not significant. D1 baseline rule, 15 windows at 60.0%, not
  significant, weekly Brier 0.202. Last decisions unchanged (H1
  challenger Brier 0.2794, D1 challenger 0.2574, both miss the 0.248
  coin-flip floor). Strategy lab: 74 trials, bar 4.38, all 8 rejected,
  nothing waiting or changed.
- **Decision:** fix day (Tue). Nothing at fail or warn; the weekly
  Brier warning cleared on its own as the demoted champion's calls aged
  out of the window, as predicted. No code change.
- **Change:** none (log only).
- **Watch next:** champion share should reach about 0 by 2026-11-18.
  If `h1.calibration_week` returns once the window is all baseline-rule
  calls, check how the baseline rule's probabilities are scored.
  Saturday 2026-11-21 is the next improve day.

## 2026-11-16 — H1 weekly Brier warning easing as demoted champion's calls age out; no code change
- **Report:** fetched at 06:36 UTC. Status `warn`, one issue:
  `h1.calibration_week` (warn) — weekly Brier 0.281 over 133 calls
  (0.297 yesterday; prev week 0.265). No `failing_jobs`, `recurring`
  empty. Live is `57b8736`; `deploy.events[0]` is that log commit
  `deployed_docs` on 2026-11-15; no refusals or rollbacks. Digest `ok`:
  newest bar 40 min old, 11 awaiting their horizon, none overdue, last
  retrain 2.9 days ago. H1 lane `baseline rule`, `floor_failures` 0,
  champion share this week 53% (64% yesterday); last decision unchanged
  (challenger Brier 0.2794 misses the 0.248 coin-flip floor). H1: 86
  windows at 51.2% vs 51.66% breakeven, not significant. D1 baseline
  rule, 14 windows at 57.1%, not significant. Strategy lab: 74 trials,
  bar 4.38, all 8 rejected, nothing waiting or changed.
- **Decision:** fix day (Mon). The only issue is the trailing 7-day
  window still half made of calls from the champion demoted on
  2026-11-11; both the champion share and the weekly Brier are falling
  as expected now that the market has reopened. Model signal, not a
  code fault, and no gate may be touched to quiet it. No code change.
- **Change:** none (log only).
- **Watch next:** champion share should reach about 0 by 2026-11-18.
  If `h1.calibration_week` persists once the window is mostly
  baseline-rule calls, check how the baseline rule's probabilities are
  scored.

## 2026-11-15 — H1 weekly Brier warning still trailing the demoted champion; no code change
- **Report:** fetched at 06:36 UTC. Status `warn`, one issue:
  `h1.calibration_week` (warn) — weekly Brier 0.297 over 110 calls
  (prev week 0.265). No `failing_jobs`, `recurring` empty. Live is
  `34f986d`; `deploy.events[0]` shows `9cbbd93` + log deployed normally
  on 2026-11-14 06:51 UTC; no refusals or rollbacks. Digest `ok`: market
  closed, 26 awaiting their horizon, none overdue, last retrain 1.9 days
  ago. H1 lane `baseline rule`, `floor_failures` 0, champion share this
  week 64% (68% yesterday); last decision unchanged (challenger Brier
  0.2794 misses the 0.248 coin-flip floor). H1: 85 windows at 51.8% vs
  51.66% breakeven, not significant. D1 baseline rule, 14 windows at
  57.1%, not significant. Strategy lab: 74 trials, bar 4.38, all 8
  rejected, nothing waiting or changed.
- **Decision:** fix day (Sun). The warning is still the trailing 7-day
  window dominated by calls from the champion demoted on 2026-11-11; the
  weekend adds no new calls, so the share falls only as old calls age
  out. Model signal, not a code fault, and no gate may be touched to
  quiet it. No code change.
- **Change:** none (log only).
- **Watch next:** champion share should reach about 0 by 2026-11-18.
  If `h1.calibration_week` persists once the window is mostly
  baseline-rule calls, check how the baseline rule's probabilities are
  scored.

## 2026-11-14 — Improve day: offline tests pin Yahoo chart parsing (44% → 98%)
- **Report:** fetched at 06:37 UTC. Status `warn`, one issue:
  `h1.calibration_week` (warn) — weekly Brier 0.289 over 128 calls
  (prev week 0.255). No `failing_jobs`, `recurring` empty. Live is
  `685eccb` (`deployed_docs` 2026-11-13); no refusals or rollbacks.
  Digest `ok`: market closed, 26 awaiting their horizon, none overdue,
  last retrain 0.9 days ago. H1 lane `baseline rule`, `floor_failures`
  0, champion share this week 68% (81% yesterday); last decision: the
  challenger's Brier 0.2794 missed the 0.248 coin-flip floor, so no
  champion. H1: 85 windows at 51.8% vs 51.66% breakeven, not
  significant. D1 baseline rule, 14 windows at 57.1%, not significant.
  Strategy lab: 74 trials, bar 4.38, all 8 rejected, nothing waiting or
  changed.
- **Decision:** improve day (Sat). The only issue is the same trailing
  Brier window still dominated by the champion demoted on 2026-11-11;
  champion share keeps falling, so no fix is due. The baseline rule's
  probabilities are capped at [0.30, 0.70], so they cannot by themselves
  push the weekly Brier far past ~0.27. For the one improvement I ran
  coverage: `infrastructure/adapters/yahoo.py` was at 44%, with
  `fetch_bars` (the parsing of Yahoo's unofficial, null-padded chart
  payload) never run in tests. Yahoo is the failover price feed that is
  always on, so this is the most useful untested path. (`domain/risk/stops.py`
  is lower, at 42%, but nothing in production calls it.) No strategy
  candidate this week.
- **Change:** `9cbbd93` — new `tests/infrastructure/adapters/test_yahoo_parse.py`
  (15 cases, no network, `httpx.MockTransport`): request conventions
  (`EURUSD=X`, `60m`/`1d`, period bounds), null-padded and short-array
  bars skipped, high/low widened to the body, volume kept only when
  reported (FX 0 → None), daily bars dated on the UTC trading day,
  empty responses yield nothing, an error payload raises, an injected
  client is not closed. No production code changed. Gates: ruff, mypy,
  1528 passed. Note for the setup: the checkout was on a detached HEAD,
  so `git push origin main` first pushed a stale local `main` and was
  rejected. Fixed by pointing `main` at HEAD; no history was rewritten.
- **Watch next:** `9cbbd93` is test-only, so it should deploy normally.
  Confirm `deploy.events[0]` shows it deployed. Champion share should
  keep falling toward 0 by about 2026-11-18; if `h1.calibration_week`
  stays once the window is mostly baseline-rule calls, check how the
  baseline rule's probabilities are scored.

## 2026-11-13 — H1 weekly Brier warning still trailing the demoted champion; no code change
- **Report:** fetched at 06:37 UTC. Status `warn`, one issue:
  `h1.calibration_week` (warn) — weekly Brier 0.293 over 142 calls
  (prev week 0.249). No `failing_jobs`, `recurring` empty. Live is
  `fd72a6d` (`deployed_docs` 2026-11-12); no refusals or rollbacks.
  Digest `ok`: 26 awaiting their horizon, none overdue, last retrain
  1.7 days ago. H1 lane `baseline rule`, `floor_failures` 0, champion
  share this week down to 81% (93% yesterday). H1: 85 windows at 49.4%
  vs 51.66% breakeven, not significant. D1 baseline rule, 14 windows at
  57.1%, not significant. Strategy lab: 74 trials, bar 4.38, all 8
  rejected, nothing waiting or changed.
- **Decision:** fix day (Fri). The warning is the trailing 7-day window
  still dominated by calls from the champion demoted on 2026-11-11; its
  share is falling as expected. Model signal, not a code fault, and no
  gate may be touched to quiet it. No code change.
- **Change:** none (log only).
- **Watch next:** champion share should keep falling toward 0 by about
  2026-11-18. If `h1.calibration_week` persists once the window is
  mostly baseline-rule calls, check how the baseline rule's
  probabilities are scored.

## 2026-11-12 — H1 champion demoted at 3/3 as designed; baseline rule predicting; no code change
- **Report:** fetched at 06:36 UTC. Status `warn`, one issue:
  `h1.calibration_week` (warn) — weekly Brier 0.282 over 144 calls
  (prev week 0.284). `h1.champion_failing` is gone. No `failing_jobs`,
  `recurring` empty. Live is `3720376` (`deployed_docs` 2026-11-11);
  no refusals or rollbacks since 2026-11-08. Digest `ok`: 25 awaiting
  their horizon, none overdue. H1 lane now `baseline rule`,
  `floor_failures` 0; last decision: champion's fresh re-grade failed
  the coin-flip floor 3 retrains in a row, so it was demoted, and
  challenger Brier 0.2579 missed the 0.248 floor, so it was not
  promoted. H1: 84 windows at 50.0% vs 51.66% breakeven, not
  significant. D1 baseline rule, 14 windows at 57.1%, not significant.
  Strategy lab: 74 trials, bar 4.38, all 8 rejected, nothing waiting or
  changed.
- **Decision:** fix day (Thu). The handover that the last run asked
  about happened cleanly: no failing job, and the lane shows `baseline
  rule`. The weekly Brier warning is a trailing window that the removed
  champion still dominates (champion share 93% this week), so it is a
  model signal and not a code fault. No code change.
- **Change:** none (log only).
- **Watch next:** `h1.calibration_week` should ease over the next week
  as baseline-rule calls replace the old champion's. If it persists
  after a full week with champion share near 0, check how the baseline
  rule's probabilities are scored.

## 2026-11-11 — H1 champion 2/3 floor failures and weekly Brier 0.294; gate handling it; no code change
- **Report:** fetched at 06:36 UTC. Status `warn`, two issues:
  `h1.calibration_week` (warn) — weekly Brier 0.294 over 144 calls
  (prev week 0.250), worse than a coin flip; `h1.champion_failing`
  (warn) — champion `auto_eurusd_1h_20261107_065435` failed its
  re-check 2/3 (challenger 0.2553 beat champion 0.2622 but missed the
  0.248 coin-flip floor, so not promoted). No `failing_jobs`, `recurring`
  empty. Live is `674a8fd` (`deployed_docs` 2026-11-10); no refusals or
  rollbacks. Digest `ok`: 26 awaiting their horizon, none overdue, so
  the `digest.resolution` fix held. H1: 83 independent windows at
  49.4% vs 51.66% breakeven, not significant. D1 baseline rule, 14
  windows at 50.0%. Strategy lab: 74 trials, bar 4.38, all 8 rejected,
  nothing waiting or changed. Feed, retrain, alerting `ok`.
- **Decision:** fix day (Wed). Checked that the weekly Brier is not a
  counting artefact: `_outcome_pairs` scores only graded calls
  (`realised_outcome` set), so voided calls cannot inflate it. Both
  issues are the live model doing badly, and the floor-failure streak
  (removal at 3/3) is the designed response. Retiring it early or
  touching the floors would mean changing an honesty gate, so no code
  change.
- **Change:** none (log only).
- **Watch next:** the next H1 retrain should make the streak 3/3 and
  hand the lane to the baseline rule unless a challenger clears the
  floors; confirm that happens cleanly (no failing job, lane shows
  `baseline rule`). `h1.calibration_week` should ease once the champion
  stops predicting.

## 2026-11-10 — `digest.resolution` cleared; only `h1.champion_failing` 1/3 left; no code change
- **Report:** fetched at 06:36 UTC. Status `warn`, one issue:
  `h1.champion_failing` (warn) — H1 champion `auto_eurusd_1h_20261107_065435`
  failed its re-check 1/3 (challenger 0.2782 vs champion 0.2577, champion
  kept). `digest.resolution` is gone: "40 awaiting their horizon, none
  overdue", so yesterday's fix (`49ca5ee`) worked. No `failing_jobs`,
  `recurring` empty. Live is `cd62362` (deployed 2026-11-09 07:01 UTC);
  no refusals or rollbacks. H1: 82 independent windows at 48.8% vs
  51.66% breakeven (not significant), weekly Brier 0.269 (prev 0.266).
  D1 baseline rule, 14 windows at 50.0%. Strategy lab: 74 trials, bar
  4.38, all 8 rejected, nothing waiting or changed. Feed, retrain,
  alerting `ok`.
- **Decision:** fix day (Tue). The only issue is the promotion gate
  doing its job (a 1/3 streak; removal at 3/3 is designed behaviour), so
  there is nothing to fix in code.
- **Change:** none (log only).
- **Watch next:** `h1.champion_failing` streak — 3/3 removes the champion
  and the baseline takes over; that is the gate, not a bug. Confirm
  `digest.resolution` stays clear through the next weekend void.

## 2026-11-09 — `digest.resolution` counted voided weekend calls as overdue; fixed
- **Report:** fetched at 06:36 UTC. Status `warn`, two issues:
  `digest.resolution` (warn) — 16 predictions "should have been graded
  by now"; `h1.champion_failing` (warn) — new H1 champion failed its
  re-check 1/3 (challenger 0.2782 vs champion 0.2577, champion kept).
  No `failing_jobs`, `recurring` empty (drift tally reset by the
  2026-11-08 rebuilds). Live is `0ff5516`; three human deploys on
  2026-11-08 (closed-market bars stopped and weekend calls voided,
  Learn book), one earlier refusal of `c8bd662` that was then deployed.
  H1: 81 independent windows (103 before the void) at 50.6% vs 51.66%
  breakeven, weekly Brier 0.265. D1 baseline rule, 14 windows at 57.1%.
  Strategy lab: 74 trials, bar 4.38, all 8 rejected, nothing waiting
  or changed. Feed, retrain, alerting `ok`.
- **Decision:** fix day (Mon). The feed was fresh and no job failed, so
  16 overdue calls pointed at the count, not the resolver. The resolver
  skips `origin='voided'` calls (`unresolved_due_by`), but the digest
  counted every unresolved row, voided ones included — the weekend calls
  voided by 74857ae. Left alone they would have become "lost" on
  2026-11-12 and turned the check into a FAIL. Could not confirm the
  origins directly (`/forecasting/audit` needs a token); the evidence is
  the timing, the drop from 103 to 81 windows, and the code path.
  `h1.champion_failing` 1/3 is the promotion gate working; no change.
- **Change:** `49ca5ee` — `collect.awaiting_grade` excludes voided calls
  from pending/overdue/lost; regression test
  `test_a_voided_call_is_not_waiting_for_a_grade`. Also made
  `_trade` in `tests/domain/journal/test_comparison.py` keyword-only
  (all callers already used keywords): `ruff check .` was failing on
  main with PLR0917 since 066e327. Gates: ruff, mypy, 1513 passed.
  Note for the setup: `python3` here is 3.11 and the package needs
  3.12; used a 3.12 venv.
- **Watch next:** `digest.resolution` should clear in the next report.
  If it still shows overdue calls, they are real (non-voided) and the
  resolver needs a look. Watch `h1.champion_failing` — it removes the
  champion at 3/3, which is the gate working, not a bug.

## 2026-11-08 — Recurring `loop.drift_detected` still 11× (no new fires); H1 champion replaced; no code change
- **Report:** fetched at 06:37 UTC. Status `warn`, one issue:
  `log.warning.loop.drift_detected` (warn), count unchanged at 11 since
  yesterday, so drift has not fired again; the tally is process-lifetime
  and clears on the next rebuild. No `failing_jobs`, no other issues.
  Live is `bdc2212` (`deployed_docs`), matching `main`; no refusals or
  rollbacks. H1: a challenger (regularized+macro) was promoted on
  2026-11-07 06:59, Brier 0.2411 vs champion 0.2455 on the same fresh
  window (margin 0.0044 >= 0.002, clears coin-flip floor). New champion
  `auto_eurusd_1h_20261107_065435`; lane record 103 independent windows
  at 56.3% vs 51.80% breakeven, CI [46.7%, 65.5%], not significant;
  `floor_failures` 0; weekly Brier 0.259 (prev 0.278). D1 baseline rule,
  18 windows at 50.0% vs 50.72%; challenger 0.2560 still misses the
  0.248 floor. Strategy lab: 74 trials, bar 4.38, all 8 rejected,
  nothing waiting or changed. Digest `ok` on all four checks.
- **Decision:** fix day (Sun). The only issue is the stale lifetime
  tally of the drift warning already analysed on 2026-11-07; it is a
  model signal, the retrain path handled it, and the promotion gate has
  now installed a better champion through its normal rules. Nothing to
  fix in code, so no change.
- **Change:** this log entry only.
- **Watch next:** the new champion's drift baseline is its own
  promotion-time test Brier; if `loop.drift_detected` fires again in the
  next few days (count > 11) against this fresh champion, check its
  fresh-window re-grade. Escalate if `floor_failures` rises or weekly H1
  Brier goes back above 0.27.

## 2026-11-07 — Recurring `loop.drift_detected` (11×); same late-October model signal, no code change
- **Report:** fetched at 06:37 UTC. Status `warn`, one issue:
  `log.warning.loop.drift_detected` (warn) — 11 drift detections in the
  log tally since the process started on 2026-10-24. `h1.calibration_week`
  has cleared: H1 weekly Brier 0.260 over 181 calls (prev week 0.271). No
  `failing_jobs`, `notes` empty. Live is `ce60460` (`deployed_docs`),
  matching `main`; no refusals or rollbacks. H1 champion
  `auto_eurusd_1h_20261006_115233`: 103 independent windows at 57.3% vs
  51.79% breakeven, CI [47.6%, 66.4%], not significant; `floor_failures`
  0; 6 retrains, champion kept (challenger 0.2564 vs champion 0.2449 on
  the same fresh window). Live calibration has applied its first
  correction cleanly (slope 0.00 cut Brier on the newer 15 outcomes from
  0.2627 to 0.2500, gain 0.0127 >= 0.002) and it shows in the lane's
  `calibration` text, which closes that watch item. D1 baseline rule, 17
  windows at 47.1% vs 50.72% breakeven; challenger 0.2560 still misses
  the 0.248 coin-flip floor. Strategy lab: 74 trials ever, bar 4.38, all
  8 rejected, nothing waiting or changed. Digest: feed, resolution,
  retrain and alerting all `ok`.
- **Decision:** improve day (Sat), but the warning comes first. I read
  `_maybe_retrain_on_drift` (`application/scheduler/service.py`) and
  `assess_drift` (`drift.py`). The watch compares live Brier over the
  last 30 independent H1 calls with the champion's promotion-time test
  Brier + 0.02, and is rate-limited to once per 24 h. The tally counts
  for the process lifetime (by design, `LogTally`), so 11 over 14 days
  means it fired about daily through the late-October rough patch that
  `h1.calibration_week` already showed. Each fire did what it should: a
  retrain that re-graded the champion on a fresh window and kept it,
  since a fresh challenger was worse. The 30-call window lags, so it can
  keep firing for a while after the weekly Brier has recovered. This is
  not a code defect. Raising the drift margin, lengthening the cooldown
  or downgrading the log level would hide the signal or slow
  adaptation, with no evidence to justify it. Following the 2026-10-31
  precedent, I made no improvement and added no strategy-lab candidate
  while a warning is open. Gates on untouched `main` (Python 3.12, ruff
  0.17.4): ruff clean, mypy clean, 816 passed.
- **Change:** this log entry only.
- **Watch next:** the count keeps rising only while drift keeps
  firing, and it resets on the next rebuild. If drift is still firing
  daily on ~2026-11-14 while the weekly Brier is under 0.27, compare
  the champion's promotion-time `test_brier` with its fresh-window
  re-grade. A stale baseline there would be a real finding, but only
  for the existing gates to act on. Escalate if `floor_failures` rises
  or the fresh-window re-grade goes above 0.250.

## 2026-11-05 — H1 weekly Brier warning persists (0.287); model signal, no code change
- **Report:** fetched at 06:36 UTC. Status `warn`, one issue:
  `h1.calibration_week` (warn) — H1 weekly Brier 0.287 over 173 calls
  (prev week 0.232), up from 0.275 on 2026-11-03; same late-October
  episode, still hovering above the alarm. No `failing_jobs`, `recurring`
  empty, `notes` empty. Live is `853e3e1` (`deployed_docs`), matching
  `main`; no refusals or rollbacks. H1 champion
  `auto_eurusd_1h_20261006_115233`: 101 independent windows at 57.4% vs
  51.80% breakeven, CI [47.7%, 66.6%], not significant; `floor_failures`
  0; 5 retrains, champion kept (challenger 0.2435 vs champion 0.2412 on
  the same fresh window). Live calibration 28/30. D1 baseline rule, 17
  windows at 47.1% vs 50.72% breakeven; challenger 0.2560 still misses
  the 0.248 coin-flip floor. Strategy lab: 74 trials ever, bar 4.38, all
  8 rejected, nothing waiting or changed. Digest: feed, resolution,
  retrain and alerting all `ok`. There is no 2026-11-04 entry; that
  run did not happen (no commit, no deploy event), so this is a
  scheduling gap, not a system fault.
- **Decision:** fix day (Thu). None of the escalation triggers from
  2026-11-03 has fired: `floor_failures` is still 0 and the fresh-window
  re-grade (0.2412) is under 0.250 and beats a freshly trained
  challenger. The live week is weak but the existing guards own model
  quality, and moving the alarm or the model to clear it would be
  lowering a bar. No code defect, so no code change.
- **Change:** this log entry only.
- **Watch next:** live calibration is 2 outcomes from its first check;
  confirm it applies cleanly and shows in the lane's `calibration` text.
  Escalate only if `floor_failures` rises, the fresh-window re-grade goes
  above 0.250, or the weekly Brier is still above the alarm on
  ~2026-11-10.

## 2026-11-03 — H1 weekly Brier warning back after one clear day; model signal, no code change
- **Report:** fetched at 06:36 UTC. Status `warn`, one issue:
  `h1.calibration_week` (warn) — H1 weekly Brier 0.275 over 169 calls
  (prev week 0.225). It cleared yesterday at 0.254 and is back today; the
  rolling week is hovering at the alarm line, so this is the same
  late-October episode, not a new one. No `failing_jobs`, `recurring`
  empty. Live is `d0956bd` (`deployed_docs`), matching `main`; no
  refusals or rollbacks. H1 champion `auto_eurusd_1h_20261006_115233`:
  99 independent windows at 57.6% vs 51.79% breakeven, CI [47.7%, 66.8%],
  not significant; `floor_failures` 0; 6 retrains, champion kept
  (challenger 0.2612 vs champion 0.2421 on the same fresh window). Live
  calibration 27/30. D1 baseline rule, 17 windows at 47.1% vs 50.72%
  breakeven; challenger 0.2576 still misses the 0.248 coin-flip floor.
  Strategy lab: 74 trials ever, bar 4.38, all 8 rejected, nothing
  waiting or changed. Digest: feed, resolution, retrain and alerting all
  `ok`.
- **Decision:** fix day (Tue). The champion-staleness check from earlier
  watch notes is already answered by the existing gates: today's
  fresh-window re-grade puts the champion at 0.2421, under the coin flip
  and well ahead of a freshly trained challenger (0.2612), with no floor
  failures. A live week at 0.275 next to a fresh-window 0.242 fits
  sampling noise from about seven independent days of overlapping
  24-hour calls. Nothing here is a code defect, and moving the alarm or
  the model to clear it would be lowering a bar. No code change.
- **Change:** this log entry only.
- **Watch next:** live calibration needs 3 more outcomes and should
  apply its first correction within days. Check that it applies cleanly
  and shows up in the lane's `calibration` text. Escalate only if
  `floor_failures` rises, the fresh-window re-grade goes above 0.250, or
  the weekly Brier stays above the alarm through ~2026-11-10.

## 2026-11-02 — H1 weekly Brier warning cleared; all clear, no change
- **Report:** fetched at 06:37 UTC. Status `ok`, `issues` empty, no
  `failing_jobs`, `recurring` empty. Live is `9711c43` (`deployed_docs`),
  matching `main`; no refusals or rollbacks. `h1.calibration_week` has
  cleared: H1 weekly Brier 0.254 over 169 calls (prev week 0.234), down
  from 0.277 yesterday. H1 champion `auto_eurusd_1h_20261006_115233`: 98
  independent windows at 58.2% vs 51.79% breakeven, CI [48.3%, 67.4%],
  not significant; `floor_failures` 0; 5 retrains, champion kept
  (challenger 0.2647 vs 0.2419 on the same fresh window). Live
  calibration 24/30. D1 baseline rule, 16 windows at 43.8% vs 50.72%
  breakeven; challenger 0.2576 still misses the 0.248 coin-flip floor.
  Strategy lab: 74 trials ever, bar 4.38, all 8 rejected, nothing
  waiting or changed. Digest: feed, resolution, retrain and alerting all
  `ok`.
- **Decision:** fix day (Mon) with nothing at fail or warn, no failing
  jobs, no recurring errors and no regression. The weekly Brier alarm
  cleared on its own as the rolling week moved on, as it did after
  2026-10-17, which supports the earlier reading that it was sampling
  noise from ~seven independent days. No code change.
- **Change:** this log entry only.
- **Watch next:** a third distinct `h1.calibration_week` fire within the
  four weeks from 2026-10-17 (i.e. by ~2026-11-14) or any rise in
  `floor_failures` means looking at champion staleness through the
  existing gates. Live calibration needs ~6 more outcomes; check its
  first correction applies cleanly.

## 2026-11-01 — H1 weekly Brier warning persists; model signal, no code change
- **Report:** fetched at 06:36 UTC. Status `warn`, one issue:
  `h1.calibration_week` (warn) — H1 weekly Brier 0.277 over 169 calls
  (prev week 0.211); the same rolling-week alarm as yesterday (0.271), not
  a new occurrence. No `failing_jobs`, `recurring` empty. Live is
  `b29b78e` (`deployed_docs`), matching `main`; no refusals or rollbacks.
  H1 champion `auto_eurusd_1h_20261006_115233`: 97 independent windows at
  57.7% vs 51.79% breakeven, CI [47.8%, 67.1%], not significant;
  `floor_failures` 0; 6 retrains, champion kept (challenger 0.2647 vs
  0.2419 on the same fresh window). Live calibration 24/30. D1 baseline
  rule, 16 windows at 50.0% vs 50.72% breakeven; challenger 0.2576 still
  misses the 0.248 coin-flip floor. Strategy lab: 74 trials ever, bar
  4.38, all 8 rejected, nothing waiting or changed. Digest: feed,
  resolution, retrain and alerting all `ok`.
- **Decision:** fix day (Sun). The only issue is the same model-quality
  signal analysed on 2026-10-31: ~seven independent days of overlapping
  24-hour windows, long-run record steady, fresh-window re-check passed,
  no floor failures. It is owned by the system's own guards, not by code;
  changing the alarm or the model to clear it would be lowering a bar. No
  code change.
- **Change:** this log entry only.
- **Watch next:** whether `h1.calibration_week` clears as the rolling week
  moves on; a distinct re-fire in the next two weeks (third in four weeks)
  or any rise in `floor_failures` means looking at champion staleness
  through the existing gates. Live calibration needs ~6 more outcomes.

## 2026-10-31 — H1 weekly Brier over the alarm again; model signal, no code change
- **Report:** fetched at 06:36 UTC. Status `warn`, one issue:
  `h1.calibration_week` (warn) — H1 weekly Brier 0.271 over 167 calls
  (prev week 0.187; same alarm fired on 2026-10-17 at 0.270 and cleared
  the week after). No `failing_jobs`, `recurring` empty. Live is
  `ea48e08` (`deployed_docs`), matching `main`; no refusals or rollbacks.
  H1 champion `auto_eurusd_1h_20261006_115233`: 96 independent windows at
  58.3% vs 51.79% breakeven, CI [48.3%, 67.7%], not significant;
  `floor_failures` 0; 6 retrains this week, champion kept (challenger
  0.2451 vs 0.2391 on the same fresh window). Live calibration 23/30. D1
  baseline rule, 16 windows at 50.0% vs 50.72% breakeven; challenger
  0.2576 still misses the 0.248 coin-flip floor. Strategy lab: 74 trials
  ever, bar 4.38, all 8 rejected, nothing waiting or changed. Digest:
  feed, resolution, retrain and alerting all `ok`.
- **Decision:** improve day (Sat), but the warning comes first, and as on
  2026-10-17 it is not a code defect. 167 hourly calls with overlapping
  24-hour windows are about seven independent days, so the weekly Brier
  swings (0.270 → 0.187 → 0.271 over three weeks) while the long-run
  record holds steady at ~58%. Model quality is owned by the system's own
  guards: the fresh-window re-check (passed, 0.2391), demotion on floor
  failures (0), and live calibration once 30 outcomes exist (23 now).
  Raising the alarm or touching the model to clear it would be lowering a
  bar. Per AGENT.md no strategy-lab candidate while a warning is open, and
  no other improvement this week. Checked the gates on untouched `main`
  (Python 3.12, ruff 0.16.9): ruff clean, mypy clean, 816 passed.
- **Change:** this log entry only.
- **Watch next:** if `h1.calibration_week` fires a third time in four
  weeks or `floor_failures` rises, look at whether the champion has gone
  stale (it dates from 2026-10-06), but only through the existing gates.
  Live calibration reaches 30 outcomes in ~7 more; check that its first
  correction applies cleanly. Note for runners: the default `python3` in
  the agent container is 3.11, and the backend needs `python3.12`.

## 2026-10-30 — All clear; no change
- **Report:** fetched at 06:37 UTC. Status `ok`, `issues` empty, no
  `failing_jobs`, `recurring` empty. Live is `8403e81` (`deployed_docs`),
  matching `main`; no refusals or rollbacks. H1 champion
  `auto_eurusd_1h_20261006_115233`: 95 independent windows at 57.9% vs
  51.79% breakeven, CI [47.8%, 67.3%], not significant; `floor_failures`
  0; weekly Brier 0.259 over 167 calls (prev 0.209); 6 retrains, champion
  kept (challenger 0.2451 vs 0.2391). Live calibration 23/30. D1 baseline
  rule, 16 windows at 50.0% vs 50.72% breakeven, not significant; weekly
  Brier 0.219 (prev 0.211) over 6 calls. Strategy lab: 74 trials ever,
  bar 4.38, all 8 rejected, nothing waiting or changed. Digest: feed,
  resolution, retrain and alerting all `ok`.
- **Decision:** fix day (Fri). No fail/warn issues, failing jobs,
  recurring errors, refusals or rollbacks, so no code change.
- **Change:** this log entry only.
- **Watch next:** H1 weekly Brier jumped to 0.259, worse than a coin flip
  (0.25) this week, though the long-run record is unchanged; watch for
  `h1.champion_failing` or a demotion. Live calibration needs ~7 more
  outcomes to reach 30. Tomorrow (Sat) is the improve day.

## 2026-10-29 — All clear; no change
- **Report:** fetched at 06:37 UTC. Status `ok`, `issues` empty, no
  `failing_jobs`, `recurring` empty. Live is `0ccc4a7` (`deployed_docs`),
  matching `main`; no refusals or rollbacks. H1 champion
  `auto_eurusd_1h_20261006_115233`: 94 independent windows at 58.5% vs
  51.79% breakeven, CI [48.4%, 67.9%], not significant; `floor_failures`
  0; weekly Brier 0.232 over 169 calls (prev 0.231); 5 retrains, champion
  kept (challenger 0.2538 vs 0.2405). Live calibration 21/30. D1 baseline
  rule, 16 windows at 50.0% vs 50.72% breakeven, not significant; weekly
  Brier 0.240 (prev 0.211) over 6 calls. Strategy lab: 74 trials ever,
  bar 4.38, all 8 rejected, nothing waiting or changed. Digest: feed,
  resolution, retrain and alerting all `ok`.
- **Decision:** fix day (Thu). No fail/warn issues, failing jobs,
  recurring errors, refusals or rollbacks, so no code change.
- **Change:** this log entry only.
- **Watch next:** H1 hit rate recovered (57.0% -> 58.5%); keep watching
  for `h1.champion_failing`. Live calibration reaches the 30-outcome floor
  in ~9 more outcomes. Saturday is the improve day.

## 2026-10-28 — All clear; no change
- **Report:** fetched at 06:37 UTC. Status `ok`, `issues` empty, no
  `failing_jobs`, `recurring` empty. Live is `2121d6c` (`deployed_docs`),
  matching `main`; no refusals or rollbacks. H1 champion
  `auto_eurusd_1h_20261006_115233`: 93 independent windows at 57.0% vs
  51.79% breakeven, CI [46.8%, 66.6%], not significant; `floor_failures`
  0; weekly Brier 0.236 over 169 calls (prev 0.237); 5 retrains, champion
  kept (challenger 0.2539 vs 0.2388). Live calibration 20/30. D1 baseline
  rule, 15 windows at 46.7% vs 50.72% breakeven, not significant; weekly
  Brier 0.252 (prev 0.216) over 6 calls. Strategy lab: 74 trials ever,
  bar 4.38, all 8 rejected, nothing waiting or changed. Digest: feed,
  resolution, retrain and alerting all `ok`.
- **Decision:** fix day (Wed). No fail/warn issues, failing jobs,
  recurring errors, refusals or rollbacks, so no code change.
- **Change:** this log entry only.
- **Watch next:** H1 hit rate has drifted down for a third day (58.7% ->
  57.0%), CI lower bound now 46.8%; watch for `h1.champion_failing`. D1
  still 46.7% on a tiny sample. Ruff drift may recur with a future release.

## 2026-10-27 — All clear; no change
- **Report:** fetched at 06:36 UTC. Status `ok`, `issues` empty, no
  `failing_jobs`, `recurring` empty. Live is `def91e1` (`deployed_docs`),
  matching `main`; no refusals or rollbacks. H1 champion
  `auto_eurusd_1h_20261006_115233`: 92 independent windows at 58.7% vs
  51.79% breakeven, CI [48.5%, 68.2%], not significant; `floor_failures`
  0; weekly Brier 0.226 over 170 calls (prev 0.231); 4 retrains, champion
  kept (challenger 0.2578 vs 0.2403). Live calibration 19/30. D1 baseline
  rule, 15 windows at 46.7% vs 50.72% breakeven, not significant; weekly
  Brier 0.240 (prev 0.217) over 6 calls. Strategy lab: 74 trials ever,
  bar 4.38, all 8 rejected, nothing waiting or changed. Digest: feed,
  resolution, retrain and alerting all `ok`.
- **Decision:** fix day (Tue). There are no fail/warn issues, failing
  jobs, recurring errors, refusals or rollbacks, so I made no code change.
- **Change:** this log entry only.
- **Watch next:** H1 CI lower bound is 48.5%, still below breakeven;
  watch for `h1.champion_failing`. D1 hit rate is still 46.7% on a tiny
  sample. Ruff drift may come back with a future release.

## 2026-10-26 — All clear; no change
- **Report:** fetched at 06:36 UTC. Status `ok`, `issues` empty, no
  `failing_jobs`, `recurring` empty (tally since 2026-10-24 06:52). Live
  is `1ab8e34` (`deployed_docs`), matching `main`; no refusals or
  rollbacks. H1 champion `auto_eurusd_1h_20261006_115233`: 91 independent
  windows at 59.3% vs 51.79% breakeven, CI [49.1%, 68.9%], not
  significant; `floor_failures` 0; weekly Brier 0.233 over 170 calls
  (prev 0.225); 5 retrains, champion kept (challenger 0.2578 vs 0.2403).
  Live calibration 19/30. D1 baseline rule, 15 windows at 46.7% vs
  50.72% breakeven, not significant; weekly Brier 0.262 (prev 0.215) over
  6 calls. Strategy lab: 74 trials ever, bar 4.38, all 8 rejected,
  nothing waiting or changed. Digest: feed, resolution, retrain and
  alerting all `ok`.
- **Decision:** fix day (Mon). No fail/warn issues, failing jobs,
  recurring errors or refusals/rollbacks, so no code change.
- **Change:** this log entry only.
- **Watch next:** H1 CI lower bound (49.1%) is closing on breakeven;
  watch for `h1.champion_failing` either way. D1 hit rate still 46.7% on
  a tiny sample. Ruff drift may recur with a future release.

## 2026-10-25 — All clear; no change
- **Report:** fetched at 06:36 UTC. Status `ok`, `issues` empty, no
  `failing_jobs`, `recurring` empty. Live is `3f38255` (`deployed`),
  matching `main`, so yesterday's `cfe5283` lint fix deployed with no
  refusal or rollback. H1 champion `auto_eurusd_1h_20261006_115233`: 90
  independent windows at 57.8% vs 51.79% breakeven, CI [47.5%, 67.5%],
  not significant; `floor_failures` 0; weekly Brier 0.211 over 172 calls
  (prev 0.235); 5 retrains, champion kept (challenger 0.2732 vs 0.2391).
  Live calibration 17/30. D1 baseline rule, 15 windows at 46.7% vs 50.72%
  breakeven, not significant; weekly Brier 0.278 (prev 0.208) over 6
  calls. Strategy lab: 74 trials ever, bar 4.38, all 8 rejected, nothing
  waiting or changed. Digest: feed, resolution, retrain and alerting all
  `ok`.
- **Decision:** fix day (Sun). No fail/warn issues, failing jobs,
  recurring errors or refusals/rollbacks, so no code change.
- **Change:** this log entry only.
- **Watch next:** keep an eye on `h1.champion_failing` and the D1 lane
  (hit rate 46.7%, weekly Brier up to 0.278 on a tiny sample). Ruff drift
  may recur with a future release.

## 2026-10-24 — Lint gate fixed for ruff >=0.16 (PLR0917)
- **Report:** fetched at about 06:40 UTC. Status `ok`, `issues` empty, no
  `failing_jobs`, `recurring` empty. Live is `58a6b43` (`deployed_docs`),
  matching `main`; no refusals or rollbacks. H1 champion
  `auto_eurusd_1h_20261006_115233`: 89 independent windows at 58.4% vs
  51.78% breakeven, CI [48.0%, 68.1%], not significant; `floor_failures`
  0; weekly Brier 0.187 over 225 calls (prev 0.272); 4 retrains, champion
  kept (challenger 0.2549 vs 0.2444). Live calibration 15/30. D1 baseline
  rule, 15 windows at 46.7% vs 50.72% breakeven, not significant.
  Strategy lab: 74 trials ever, bar 4.38, all 8 rejected, nothing waiting
  or changed.
- **Decision:** improve day (Sat), with nothing to fix. I used the week's
  one improvement on the lint-gate drift flagged since 2026-10-20: with
  ruff 0.17.2, which `ruff>=0.7` resolves to today, `ruff check .` fails
  on untouched `main` with 3 PLR0917 errors. I fixed the code instead of
  pinning ruff. No strategy-lab candidate this week.
- **Change:** `cfe5283`. `vol_audit._overall_verdict` and
  `PlanBook._consider` (`strategy_lab/simulator.py`) now take their
  trailing arguments by keyword, like `PlanBook.on_bar`. Their callers
  were updated, and behaviour is unchanged. The `_outcome` helper in
  `tests/domain/tips/test_scoring.py` now takes `*prices` and is typed,
  which removes its `type: ignore`. Gates: ruff 0.17.2 clean, mypy clean,
  816 passed. No test added because nothing behaves differently.
  (`ruff format --check` reports differences that already existed in both
  files; it is not a gate, and I left them alone.)
- **Watch next:** confirm `cfe5283` shows as `deployed` with no rollback.
  A later ruff release may add rules again, and a dev-dep upper bound
  would stop that drift if it recurs. Keep watching `h1.champion_failing`
  and the D1 hit rate (down to 46.7%).

## 2026-10-23 — All clear; no change
- **Report:** fetched at 06:37 UTC. Status `ok`, `issues` empty, no
  `failing_jobs`, `recurring` empty (tally since 2026-10-20 07:00), so the
  apscheduler max-instances warning is still gone. Live is `d1603f3`
  (`deployed_docs`), matching `main`; no refusals or rollbacks. H1 champion
  `auto_eurusd_1h_20261006_115233`: 88 independent windows at 58.0% vs
  51.78% breakeven, CI [47.5%, 67.7%], not significant; `floor_failures`
  0; weekly Brier 0.209 over 227 calls (prev 0.243); 5 retrains this week,
  champion kept (challenger 0.2549 vs 0.2444). Live calibration 15/30. D1
  baseline rule, 15 windows at 53.3% vs 50.72% breakeven, not significant.
  Strategy lab: 74 trials ever, bar 4.38, all 8 rejected, no
  `strategies.*` issues. Digest: feed, resolution, retrain and alerting
  all `ok`.
- **Decision:** fix day (Fri). No fail/warn issues, failing jobs,
  recurring errors or refusals/rollbacks, so no code change.
- **Change:** this log entry only.
- **Watch next:** the max-instances warning should stay out of
  `recurring`; H1 hit rate recovered to 58.0% and the weekly Brier
  improved, but keep an eye on `h1.champion_failing`. Tomorrow is the
  improve day: the ruff pin / PLR0917 fix is still the first item.

## 2026-10-22 — All clear; no change
- **Report:** fetched at 06:36 UTC. Status `ok`, `issues` empty, no
  `failing_jobs`, `recurring` empty, so the apscheduler max-instances
  warning has still not come back since the `b8bfa4f` deploy. Live is
  `acde97e` (`deployed_docs`), matching `main`; no refusals or rollbacks.
  H1 champion `auto_eurusd_1h_20261006_115233`: 87 independent windows at
  56.3% vs 51.78% breakeven, CI [45.9%, 66.3%], not significant;
  `floor_failures` 0; weekly Brier 0.231 over 235 calls (prev 0.230,
  down from yesterday's 0.238); 5 retrains this week, champion kept
  (challenger 0.2579 vs 0.2422). Live calibration 14/30. D1 baseline rule,
  15 windows at 53.3% vs 50.71% breakeven, not significant. Strategy lab:
  74 trials ever, bar 4.38, all 8 rejected, no `strategies.*` issues.
  Digest: feed, resolution, retrain and alerting all `ok`.
- **Decision:** fix day (Thu). There are no fail/warn issues, failing jobs,
  recurring errors or refusals/rollbacks, so I made no code change.
- **Change:** this log entry only.
- **Watch next:** `h1.calibration_week` and `h1.champion_failing` (the H1
  hit rate dropped from 58.1% to 56.3% in a day). The max-instances warning
  should stay out of `recurring`. Saturday: the ruff pin / PLR0917 fix is
  still the first improve-day item.

## 2026-10-21 — Max-instances warning gone after the drift-retrain fix; no change
- **Report:** fetched at 06:36 UTC. Status `ok`, `issues` empty, no
  `failing_jobs`, `recurring` empty (tally since 2026-10-20 07:00, the
  restart after the deploy). So the apscheduler `maximum number of running
  instances` warning has not come back in about 23.5 hours. Live is
  `dcf9a18` (`deployed`, with `b8bfa4f`), matching `main`; no refusals or
  rollbacks. H1 champion `auto_eurusd_1h_20261006_115233`: 86 independent
  windows at 58.1% vs 51.78% breakeven, CI [47.6%, 68.0%], not
  significant; `floor_failures` 0; weekly Brier 0.238 over 262 calls (prev
  0.200); 4 retrains this week, champion kept (challenger 0.2591 vs
  0.2433). Live calibration 12/30. D1 baseline rule, 15 windows at 40.0%
  vs 50.71% breakeven, not significant. Strategy lab: 74 trials ever, bar
  4.38, all 8 rejected, no `strategies.*` issues.
- **Decision:** fix day (Wed) with no fail/warn issues, failing jobs,
  recurring errors or refusals/rollbacks, so no code change. The ruff
  >=0.16 PLR0917 drift from yesterday is a latent gate problem, not a
  report issue, so it waits for an improve day.
- **Change:** this log entry only.
- **Watch next:** the max-instances warning should stay out of `recurring`.
  Also watch for `h1.calibration_week` (the Brier is rising again, 0.238)
  and `h1.champion_failing`. Saturday: the ruff pin / PLR0917 fix is the
  first improve-day item. A strategy-lab candidate is allowed only if
  nothing outranks it.

## 2026-10-20 — Drift retrains no longer stall the resolve job
- **Report:** fetched at 06:37 UTC. Status `warn`, one issue: recurring
  `apscheduler ... skipped: maximum number of running instances reached`
  (12× since 2026-10-14 11:38). No `failing_jobs`; live is `04aecf1`
  (`deployed_docs`), matching `main`; no refusals or rollbacks. H1 champion
  `auto_eurusd_1h_20261006_115233`: 85 independent windows at 58.8% vs
  51.78% breakeven, CI [48.2%, 68.7%], not significant; weekly Brier 0.231
  (prev 0.218); 5 retrains this week, champion kept. Live calibration
  12/30. D1 baseline rule, 15 windows at 53.3%. Strategy lab: 74 trials
  ever, bar 4.38, all 8 rejected.
- **Decision:** fix day (Tue), acting on the warn. The tally keys on the
  template, so the job name isn't in the report, but the code shows it:
  `run_resolve_once` (every 15 min) awaited `_maybe_retrain_on_drift`, which
  ran the roughly hour-long retrain inline. That skips about 4 resolve ticks
  per drift retrain, and 5 H1 retrains in a week against a weekly cadence
  means drift retrains happened. 12 skips fits about 3 of them. Resolution
  also stalled while each one ran.
- **Change:** `b8bfa4f`: when the scheduler is running, the drift retrain
  now runs as its own one-shot `drift_retrain` job, so resolve returns at
  once. On-demand cycles with no scheduler still run it inline. Drift
  thresholds, cooldown and the retrain lock are unchanged. Two regression
  tests in `tests/application/test_scheduler_jobs.py`. Gates: mypy clean,
  816 passed. ruff passes at 0.15.0 but **fails on untouched `main` code
  with ruff >=0.16** (new PLR0917 in `vol_audit.py`, `simulator.py`,
  `test_scoring.py`), because dev deps are unpinned (`ruff>=0.7`).
  Also: `python3` here is 3.11 and the package needs >=3.12, so I used
  `python3.12`.
- **Watch next:** the `maximum number of running instances` warning should
  stop growing after this deploys (the tally resets on restart). If it comes
  back, another job is the cause. Confirm `b8bfa4f` shows as `deployed`.
  The ruff drift needs its own run: pin ruff or fix the 3 PLR0917 sites.

## 2026-10-19 — All clear; no change
- **Report:** fetched at 06:37 UTC. Status `ok`, `issues` empty, no
  `failing_jobs`, `recurring` empty. Live is `11cf92a` (`deployed_docs`,
  yesterday's log entry), matching `main`; no refusals or rollbacks. H1
  champion `auto_eurusd_1h_20261006_115233`: 84 independent windows at
  58.3% vs 51.77% breakeven, CI [47.7%, 68.3%], not significant;
  `floor_failures` 0; weekly Brier 0.225 over 263 calls (prev 0.228);
  latest retrain kept the champion (challenger 0.3042 vs 0.2452). Live
  calibration 11/30. D1 baseline rule, 14 windows at 50.0%; challenger
  48.9% still under the 50.71% floor. Strategy lab: 74 trials ever, bar
  4.38, no `strategies.*` issues.
- **Decision:** fix day (Mon) with no fail/warn issues, failing jobs,
  recurring errors or refusals/rollbacks, so no code change.
- **Change:** this log entry only.
- **Watch next:** `h1.champion_failing` or a returning
  `h1.calibration_week`; live calibration 11/30; Saturday (new calendar
  week) a strategy-lab candidate is allowed if nothing outranks it.

## 2026-10-18 — H1 calibration warning cleared; all clear, no change
- **Report:** fetched at 06:37 UTC. Status `ok`, `issues` empty, no
  `failing_jobs`, `recurring` empty. Live is `9e49c52` (`deployed_docs`,
  yesterday's log entry), matching `main`; no refusals or rollbacks. H1
  champion `auto_eurusd_1h_20261006_115233`: 83 independent windows at
  57.8% vs 51.77% breakeven, CI [47.1%, 67.9%], not significant;
  `floor_failures` 0; weekly Brier 0.235 over 263 calls (prev 0.223), back
  under the 0.27 alarm, so `h1.calibration_week` cleared on its own. Live
  calibration 10/30. D1 baseline rule, 14 windows at 50.0%; challenger
  48.9% still under the 50.71% floor. Strategy lab: 8 evaluated, all
  rejected; 74 trials ever, bar 4.38.
- **Decision:** fix day (Sun) with no fail/warn issues, failing jobs,
  recurring errors or refusals/rollbacks, so no code change. Yesterday's
  call holds: the Brier spike was noise over overlapping windows, not a
  defect.
- **Change:** this log entry only.
- **Watch next:** `h1.champion_failing` or a returning
  `h1.calibration_week`; live calibration 10/30; next Saturday (a new
  calendar week) a strategy-lab candidate is allowed if nothing outranks it.

## 2026-10-17 — H1 weekly Brier crossed the alarm; model signal, no code change
- **Report:** fetched at 06:43 UTC. Status `warn`, one issue:
  `h1.calibration_week` (warn) — H1 weekly Brier 0.271 over 210 calls vs
  the 0.27 alarm (prev week 0.228; trend 0.200 → 0.217 → 0.223 → 0.242 →
  0.245 → 0.271 across recent runs). No `failing_jobs`, `recurring` empty.
  Live is `47644ec` (`deployed_docs`), matching `main`; no refusals or
  rollbacks. H1 champion `auto_eurusd_1h_20261006_115233`: 82 independent
  windows at 56.1% vs 51.77% breakeven, CI [45.3%, 66.3%], not
  significant; `floor_failures` 0; latest retrain kept it (challenger
  0.2699 vs champion 0.2447 re-graded on the same fresh window). Live
  calibration 10/30. D1 baseline rule, 14 windows at 50.0%; challenger
  48.9% still under the 50.71% floor. Strategy lab: 8 evaluated, all
  rejected; 74 trials ever, bar 4.38.
- **Decision:** improve day (Sat), but the one warning comes first and it
  is not a code defect. The weekly Brier is a plain mean over 210 hourly
  calls whose 24-hour windows overlap — about five independent days — so
  it is a noisy model-quality signal, and the computation
  (`_brier(_outcome_pairs(week))` in `self_report.py`) is correct. The
  system's own guards own model quality: the fresh-window re-check (the
  champion passed it at 0.2447), demotion after repeated floor failures,
  and live calibration at 30 outcomes. Raising the 0.27 alarm or touching
  the model to clear the warning would be lowering a bar. AGENT.md allows
  a strategy-lab candidate only when no warning needs the run, so none
  this week; no other improvement either, to keep this week's change
  attributable.
- **Change:** this log entry only.
- **Watch next:** whether `h1.calibration_week` persists next week, and
  especially whether the champion starts failing its re-check
  (`h1.champion_failing`) — that is the real signal; live calibration
  10/30; if the warning clears, a strategy candidate is fair game next
  Saturday.

## 2026-10-16 — All clear; no change
- **Report:** fetched at 06:42 UTC. Status `ok`, `issues` empty, no
  `failing_jobs`, `recurring` empty (none after the dependency-pinning
  deploy). Live is `4748f6a` (`deployed_docs`, yesterday's log entry),
  matching `main`; no refusals or rollbacks. H1 champion
  `auto_eurusd_1h_20261006_115233`: 81 independent windows at 56.8% vs
  51.77% breakeven, CI [45.9%, 67.0%], not significant; weekly Brier 0.242
  (prev 0.245); last challenger (technical) 0.2686 lost to 0.2393. Live
  calibration 8/30. D1 still on the baseline rule (14 windows, 42.9%, was
  57.1%); challenger 48.9% still under the 50.71% floor. Strategy lab: 8
  evaluated, all rejected; 74 trials ever, bar 4.38.
- **Decision:** fix day (Fri) with nothing at fail/warn, so no code change.
  H1 moved 47/80 → 46/81, and D1's rate fell with the window count still
  at 14. Both are expected: `select_independent` walks from the newest
  call backwards, so each new resolved call can re-pick the whole chain of
  kept windows. That is overlap collapsing working as designed, not a
  regression.
- **Change:** this log entry only.
- **Watch next:** first live-calibration check at 30 (8 now); D1 challenger
  vs floors; Saturday is the improve day, and a strategy-lab candidate is
  still allowed this week.

## 2026-10-15 — All clear after four owner deploys; no change
- **Report:** fetched at 06:42 UTC. Status `ok`, `issues` empty, no
  `failing_jobs`, `recurring` empty. Live is `b295edd` (`deployed`, the
  owner's "Pin every runtime dependency"), matching `main`; the owner's
  `9b9383f`, `77971a1` and `4578b2a` also deployed (one earlier attempt of
  `9b9383f` was `refused_protected` for `ops/autodeploy.sh`, then deployed
  without it). H1 champion `auto_eurusd_1h_20261006_115233`: 80 independent
  windows at 58.8% vs 51.77% breakeven, CI [47.8%, 68.9%], not yet
  significant; weekly Brier 0.223 (prev 0.235). Live calibration 7/30. D1
  still on the baseline rule (14 windows, 57.1%); challenger hit rate 48.9%
  misses the 50.71% floor. Strategy lab: 8 evaluated, all rejected; 74
  trials ever, bar now 4.38.
- **Decision:** fix day (Thu) with no fail/warn issues, failing jobs,
  recurring errors or refusals/rollbacks of agent commits, so no code
  change. The H1 figures are stable since the re-grade: 47/79 → 47/80, one
  new losing window, no silent jump.
- **Change:** this log entry only.
- **Watch next:** first live-calibration check at 30; D1 challenger vs
  floors; any `recurring` warnings after the dependency pinning deploy.

## 2026-10-14 — All clear after the owner's re-grade deploy; no change
- **Report:** fetched at 06:32 UTC. Status `ok`, `issues` empty, no
  `failing_jobs`, `recurring` empty. Live is `d94ffc2` (`deployed`, the
  owner's "Re-grade graded calls on their own finished bar"); the three
  owner pushes before it (`e284758`, `950244f`, `b8055ab`) also deployed
  cleanly. H1 champion `auto_eurusd_1h_20261006_115233`: 79 independent
  windows at 59.5% vs 51.77% breakeven, CI [48.5%, 69.6%], not yet
  significant; weekly Brier 0.200 (prev 0.254). Live calibration 7/30. D1
  still on the baseline rule (13 windows, 46.2%); its challenger's Brier
  0.260 misses the 0.248 coin-flip floor. Strategy lab: 8 candidates
  evaluated, all rejected; 74 trials ever, bar now 4.38.
- **Decision:** fix day (Wed) with no fail/warn issues, failing jobs,
  recurring errors or deploy refusals/rollbacks, so no code change. Note: the
  H1 win rate moved from 53.2% (yesterday's history) to 59.5% on the same 79
  windows — that is the owner's re-grade onto finished bars, not new
  evidence of skill.
- **Change:** this log entry only.
- **Watch next:** that the re-graded H1 figures stay stable (no further
  silent jumps on an unchanged window count); first live-calibration check at
  30; D1 champion vs floors; GDELT rate-limit warnings in `recurring`.

## 2026-10-13 — Report reachable again, all clear; no change
- **Report:** fetched at 13:14 UTC. Status `ok`, `issues` empty, no
  `failing_jobs`, `recurring` empty. Live is `7094655` (`deployed_docs`); the
  previous push `8c8dd6d` deployed cleanly. H1 champion
  `auto_eurusd_1h_20261006_115233`: 79 independent windows at 55.7% vs 51.79%
  breakeven, CI [44.7%, 66.1%], not yet significant; weekly Brier 0.217 (prev
  0.241). Live calibration 7/30. D1 still on the baseline rule (13 windows,
  46.2%); its challenger misses the coin-flip floor.
- **Decision:** fix day (Tue) with no fail/warn issues, failing jobs or
  recurring errors, so no code change. The earlier "unreachable" entry today
  was a sandbox-egress problem that has since cleared.
- **Change:** this log entry only.
- **Watch next:** H1 independent sample and first live-calibration check;
  whether D1 ever gets a champion past the floors; GDELT rate-limit warnings
  reappearing in `recurring`.

## 2026-10-13 — Report unreachable from the agent sandbox; no change
- **Report:** could not be fetched. `/api/v1/health/report` and `/digest` both
  failed with `CONNECT tunnel failed, response 403`: the agent environment's
  egress proxy denies `trade-mentor.duckdns.org` by network policy. This says
  nothing about the server's own health; the deploy state is unknown to me.
- **Decision:** no code change, as required when the report cannot be read.
  Today is a fix day (Tue) and there is no other evidence to act on.
- **Change:** this log entry only.
- **Watch next:** the owner needs to allow `trade-mentor.duckdns.org` in the
  agent environment's network policy (or switch it to a policy that permits
  it); until then every run is blind and will change nothing.

## 2026-10-13 — Autonomy set up (human)
- **Report:** status OK. H1 champion `auto_eurusd_1h_20261006_115233` live since
  2026-10-06 (58.3% test accuracy vs ~51.8% breakeven); 78 independent H1
  windows at 53.8%, not yet significant. Live calibration 6/30 toward its first
  check. Recurring warning: GDELT rate limiting.
- **Decision:** introduced the self-report, the server auto-deploy with
  refusal/rollback, the pinned honesty gates and this log. Owner chose full
  autonomy with Opus 5.5.
- **Change:** weekly report job (Sat 06:00 UTC) + `/api/v1/health/report`;
  digest now grades only the primary lane against its own breakeven.
- **Watch next:** whether the live champion holds above breakeven as its
  independent sample grows; first live-calibration decision (~late November);
  GDELT rate-limit frequency.
