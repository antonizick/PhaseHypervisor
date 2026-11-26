# PHX Architecture

> Skeleton from Phase 01; Phase 02, 04, 05, 06, 07, 08, 11 and 12a, 12d and 12f components documented below. Each later phase fills in its components; keep this file in sync with the code.

## Components
| Component | Module (planned) | Phase | Role |
|---|---|---|---|
| CLI | `src/phx/__main__.py`, `cli.py` | 02 | argparse entry point `phx` |
| State and logging | `paths.py`, `logging.py`, `redact.py` | 02 | state dirs, JSONL log, secret redaction |
| Plan parser | `plan.py` | 04 | rows, IDs, ordering, deps, status, model alias, gates, owner questions, drift |
| Session runner | `runner.py`, `classify.py` | 05 | launch via `ai-provider run -p`, stream-json capture, exit classification |
| Verifier and recovery | `verify.py`, `recover.py`, `triage.py` | 06 | independent post-phase checks, blocked-status repair, retry/resume |
| Supervisor | `supervisor.py`, `locks.py`, `state.py`, `notify.py`, `vault.py`, `detach.py` | 07 | `phx run / status / resume / stop / log / answer`, locks, state, waits, notifications, detached runs, vault summary |
| Preflight | `preflight.py`, `prompts/PHX_preflight.md` | 08 | one interactive question sweep before a hands-off run; staleness check in `phx run` |
| Live progress | `progress.py` | 12d | stream-event-derived session activity, step counts, ETA and stall warnings for `phx status` and `phx watch` |
| Resource report | `report/` (`load.py`, `model.py`, `rules.py`, `render.py`, `svg.py`, `projects.py`) | 12f, 12g | read-only aggregation of `run.jsonl` into period trends and fixed-rule recommendations, plus project summaries read from each repo's `main`; terminal, JSON, Markdown, vault and SVG output |
| Timeline upkeep | `timeline.py` | ad hoc (ADR-0030) | best-effort refresh of the project's generated timeline on a clean `main`: when stale (claim, close-out), after each session, at run end, and every 30 min to extend open bars; one `docs(plan): refresh timeline` commit each; never raises |
| Method package (plugin) | `.claude-plugin/marketplace.json`, `plugins/phased-project/` | 12a | the `phased-project` skill and templates (which write each repo's `/phase` and `/phase-add`) and `/phx`, as a Claude Code plugin; not Python, not imported by `phx` |

## Phase 02 modules (built)
| Module | Role |
|---|---|
| `cli.py`, `__main__.py` | argparse entry point. Global flags `--state-dir`, `-v/--verbose`, `--version`. The `COMMANDS` table maps each subcommand to its help text and the phase that implements it (all implemented since Phase 08). |
| `paths.py` | `default_state_root()` (`$XDG_STATE_HOME/phx`, else `~/.local/state/phx`), `state_dir(repo)`, `sessions_dir()`, and `load_config(repo)` reading `<repo>/.phx/config.toml` into the frozen `Config` dataclass (`test_command`, `max_budget_usd`, `poll_interval_s`, `limit_poll_interval_s`, `triage`, from Phase 05 `idle_timeout_s`, `wall_timeout_s`, from Phase 06 `test_timeout_s`). Unknown keys or wrong types raise `ValueError`. `parse_config(text, source)` parses TOML text from anywhere (Phase 04 reads it from `main`). |
| `logging.py` | `EventLog(path)`: one redacted JSON object per line (`ts` as `YYYY-MM-DD HH:MM:SS TZ`, `epoch`, `event`, `phase`, `reason`, extra fields), a single `O_APPEND` write plus `fsync` per record (safe for concurrent appenders), optional human-readable stderr mirror. |
| `redact.py` | `redact()` / `redact_text()`: `sk-or-…`, `sk-ant-…`, `ANTHROPIC_AUTH_TOKEN=…`, `ANTHROPIC_API_KEY=…`, `Authorization: Bearer …`, `ghp_`/`gho_`/`github_pat_` tokens, in strings and nested JSON. Every `EventLog` write goes through it. |

## Phase 04: plan model (`plan.py`, built)
Pure, read-only. Every file comes from `main` through `git show main:<path>` (`show_main`), never the working tree.

```
load_plan(repo) ──► Plan
  locate_plan        <PREFIX>_IMPLEMENTATION_PLAN.md (prefix from CLAUDE.md if several) or legacy IMPLEMENTATION_PLAN.md
  parse_phase_table  columns by header name: Phase, Phase Name, AI Model to Use, Depends on, Status, Prompt…, Gate (optional)
  Gate               column → prompt header `**Gate:**` → inferred `review` (publishing mention) → `auto`
  parse_questions    "## … questions" table: #, Question, Status…/Proposed default, Needed by
  parse_contract     `^PHX-CONTRACT: (\d+)\b` in .claude/commands/phase.md
  test command       .phx/config.toml test_command → shared instructions' first clause → none
load_live(repo) ──► LiveState   phase-* branches; worktrees (porcelain) with last commit and uncommitted count
detect_drift(plan, live) ──► [Drift]   unclaimed · stale-claim · unknown-phase
next_eligible(plan) ──► Eligibility(next, resume, reasons)
```

| Type | Fields / meaning |
|---|---|
| `Plan` | `repo`, `plan_file`, `prefix` (`None` = legacy), `phases` (sorted), `questions`, `test_commands` (tuple), `test_source` (`config` / `shared-instructions` / `None`), `contract`, `problems`; `phase(id)`, `open_questions_for(id)`, `check_contract()` (raises `ContractError`: "repo not yet migrated" or unknown version) |
| `Phase` | `id`, `name`, `model` (cell text), `alias` (`opus`/`sonnet`/`haiku`/`fable` or `None`), `depends_on`, `status` (`Status`), `prompt` (path), `gate` (`Gate`), `gate_source` (`column`/`prompt`/`inferred`/`default`), `line`; `require_alias()` raises `UnknownModel` (R2) |
| `OwnerQuestion` | `id` (string, e.g. `"6"`, `"Q3"`), `question`, `status` (cell), `needed_by` (phase IDs); `open` iff the Status cell starts with `Open`, any case, ignoring leading `**` (contract §3) |
| `Eligibility` | `next` (lowest ⬜ with deps ✅ and no open question needing it), `resume` (🔄 phases), `reasons` (every other phase → why). Gate is not considered here; the supervisor applies it (ADR-0013). |
| `LiveState`, `Worktree`, `Drift` | branches → phase ID; phase worktrees (`path`, `branch`, `phase`, `last_commit` ISO, `uncommitted`); drift `kind` and `detail` |

Errors vs problems: anything that makes the plan untrustworthy (malformed or duplicate ID, short row, missing column, unreadable status, unknown Gate, invalid config) raises `PlanError` with the line number; softer inconsistencies go to `Plan.problems` (ADR-0013). Phase IDs sort by `(number, letter)`. `phx plan` (`cli.plan_report`) shows all of it, as text or `--json`.

Runtime state lives outside the repo in `~/.local/state/phx/<repo-name>/` (`run.jsonl`, `state.json`, `sessions/`). Per-repo overrides: `<repo>/.phx/config.toml`.

## Phase 05: session runner and exit classifier (`runner.py`, `classify.py`, built)
```
run_session(repo, state, phase, prompt, alias, log, config, resume?, on_progress?, tracker?) ──► SessionOutcome
  find_launcher       ai-provider on PATH → ~/.local/bin/ai-provider ($HOME of the given env) → claude (logged warning, R7)
  provider_snapshot   `ai-provider get`; on OpenRouter `ai-provider env` parsed in memory against an allowlist → mapped model
  build_argv          <launcher> -p <prompt> --model <alias> --permission-mode bypassPermissions
                      --output-format stream-json --verbose (--session-id <uuid> | --resume <id>)
                      [--max-turns N] [--max-budget-usd X  (OpenRouter + config only, R9)]
  build_env           + PHX_AUTO=1, − ANTHROPIC_MODEL
  Popen               cwd = repo main checkout, own process group, stdin /dev/null
  stream loop         stdout lines → redacted → sessions/<phase>-<n>.jsonl; JSON events → on_event (heartbeat),
                      tracker.feed (Phase 12d), last 20 kept, `result` remembered; stderr → redacted 50-line tail
  tick (Phase 12d)    every loop turn: stall `warning` once per quiet spell (half the idle timeout, names the tool
                      in flight), `on_progress(snapshot)` at most every progress_interval_s or at once on a stage change
  timeouts            idle (no event for idle_timeout_s) / wall (wall_timeout_s) → SIGTERM group, SIGKILL after 10 s
  classify(...)       → Classification;  Usage.from_result(result) → tokens, cost, durations, per-model usage
  run.jsonl           `launch` (argv, cwd, session, transcript, provider, mapped model, budget, timeouts),
                      `launcher_fallback`, `warning` (stall), `timeout`, `session_end` (class, reason, reset_at,
                      kind, result line, tokens, cost)
  (permission_mode, extra_args: only for the tool-less triage session, Phase 06)
probe(state, log) ──► Classification   `-p ok --model haiku --max-turns 1`, cwd = state dir, no PHX_AUTO,
                                        clean answer = complete (R8)
```

`classify(exit_code, result, last_events, stderr_tail, *, timed_out, provider, expect_result_line, now)` is pure. Priority (ADR-0014): timeout → when the session ended in error: rejected `rate_limit_event` / `You've hit your …` → `usage_limit` (reset from `resetsAt`, else `parse_reset` of the text, local aware datetime) → `rate_limit`/429 (`usage_limit` without reset on Pro, `provider_error(rate_limited)` on OpenRouter) → `auth_error` → `provider_error` (`budget`, `credits`, `server`, `invalid_request`, `unknown`) → `crash` for other error subtypes; when it ended cleanly: the `PHX-RESULT` line (`parse_result_line`, contract §6, last line wins, malformed = none) → `complete`/`blocked`/`refused`, else `no_result`; no `result` event: `auth_error` if stderr says so, else `crash`.

| Class | Meaning | Typical next step (Phases 06/07) |
|---|---|---|
| `complete` / `blocked` / `refused` | the session's own result line | verify (R6) |
| `no_result` | ended cleanly, no valid line | verify |
| `usage_limit` | Pro window exhausted; `reset_at` if known, `kind` = limit type | wait, probe, `--resume` (ADR-0006) |
| `auth_error` | login expired / bad key | notify Nick, stop |
| `provider_error` | `credits`, `rate_limited`, `server`, `budget`, `invalid_request`, `unknown` | retry or stop by kind |
| `timeout` | `idle` or `wall` | recover/resume |
| `crash` | no result event, signal, `error_during_execution`, max turns | recover/resume |

Test doubles: `tests/fakes/claude` replays a fixture (`PHX_FAKE_STREAM`, `PHX_FAKE_EXIT`, `PHX_FAKE_DELAY`, `PHX_FAKE_HANG`, `PHX_FAKE_STDERR`, `PHX_FAKE_IGNORE_TERM`, `PHX_FAKE_ARGV_LOG`) and enforces `--verbose`; `tests/fakes/ai-provider` answers `get` (`PHX_FAKE_PROVIDER`), `env` (`PHX_FAKE_ENV`) and `run` (execs the fake claude). Put `tests/fakes` first on the child's `PATH` and set its `HOME` to a temp dir. Fixtures and their provenance: `tests/fixtures/streams/README.md`.

## Phase 06: verifier and recovery (`verify.py`, `recover.py`, `triage.py`, built)
```
capture_baseline(repo) ──► Baseline(main_head, dirty)          taken by the supervisor before each launch
run_session(...) ──► SessionOutcome                              (Phase 05)
handle_outcome(repo, outcome, state, log, recoveries, baseline, config) ──► Decision
  auth_error / provider_error ─────────────────────────────────► decide (no verification)
  row 🔄 and (result line "blocked" or wip(phase-NN): blocked commit) ─► repair_blocked  (the only write)
  verify_phase(repo, NN, classification, baseline) ──► Verdict    reads main; tests in a temp clone
  live_sessions(repo, NN, since) only before a retry: claude processes in the worktree (always) or the
                               main checkout (only headless `/phase` ones, or ones that started before work
                               on NN that is newer than `since`, PHX's last session end; ADR-0019); pty hosts skipped
  decide(NN, classification, verdict, session_id, recoveries, live) ──► Decision
  triage.summarize(...)        haiku, tool-less, on a pause after blocked / needs_review / failed
  run.jsonl                    verify · repair / repair_skipped · triage · decision
check_resumable(repo, NN, since) ──► Resumability   R14: before resuming a 🔄 phase; names ignored idle sessions
```

**Checks** (`Check(name, status pass|fail|skip, evidence, required)`), all read from `main` and the main checkout without writing:

| Row on `main` | Checks |
|---|---|
| `✅` | `branch_merged`, `branch_deleted`, `worktree_removed`, `phase_log` (latest `✅` entry, Timeline first), `pushed` (optional, local `origin/main` ref), `tests` (temp clone of `main`) |
| `⛔` | `question_recorded` (an open question names the phase), `phase_log` (latest `⛔` entry, Timeline with a `blocked` interval), `branch_kept` (optional) |
| `🔄` | `work_in_progress` (optional: worktree, last commit, uncommitted count) |
| any, `refused` session | `main_unchanged` (optional, against the baseline); no tests |
| always | `status`, `main_checkout` (on `main`), `main_clean` (no new uncommitted files since the baseline) |

**Verdict outcome:** `needs_review` if the `PHX-RESULT` line disagrees with the repo (status, phase ID, `merged`, `pushed`, question IDs; `refused` with the row `🔄` or `main` moved); else `failed` if a required check failed; else the row's state: `complete`, `blocked`, `in_progress`, `not_started`. `missing` state (plan unreadable, phase not in the table) is always `failed`.

**Test commands** (ADR-0015): `parse_command` splits on `&&` into `cd DIR` and word steps with `NAME=value` prefixes, quotes and globs (`**` recursive); anything else is `UnsupportedCommand`. `run_command` runs each step with an argument list in the clone; a missing path is `skip` for a shared-instructions command (ADR-0013), `fail` for a `.phx/config.toml` one.

**Decision table** (`recover.decide`, first matching row wins; `rule` is logged):

| # | Session class | Verdict | Action | Rule |
|---|---|---|---|---|
| 1 | `auth_error` | not verified | pause, notify | `auth_error` |
| 2 | `provider_error` (any kind) | not verified | pause, notify; no retry that could burn credit | `provider_error` |
| 3 | any other | `needs_review` | pause, notify, report with both sides | `needs_review` |
| 4 | `refused` | any | pause with the agent's reason; no repair | `refused` |
| 5 | any other | `failed` | pause with the report | `verification_failed` |
| 6 | `complete`, `no_result`, `timeout`, `crash`, `usage_limit` | `complete` | next phase | `complete` |
| 7 | `blocked`, `no_result`, `crash`, … | `blocked` (after the `⛔` repair if needed) | pause, notify, question IDs | `blocked` |
| 8 | `usage_limit` | `in_progress` / `not_started` | wait (Phase 07), then `--resume` the same session with the continue prompt | `usage_limit` |
| 9 | `no_result` | `not_started` | pause | `no_result_unclaimed` |
| 10 | `timeout` / `crash` / `no_result` | `in_progress` / `not_started`, live Claude process | pause ("another session is running phase NN" / "open in the main checkout") | `live_session` |
| 11 | same | same, `recoveries == 0` | `--resume <session>` with the continue prompt | `retry_resume` |
| 12 | same | same, `recoveries == 1` (or no session ID) | fresh `/phase NN --auto` | `retry_fresh` |
| 13 | same | same, `recoveries >= 2` | pause | `retries_exhausted` |
| 14 | no verdict / anything else | | pause | `unverified` / `unexpected` |

`Decision`: `action` (`next_phase`, `pause`, `wait`, `resume_session`, `fresh_session`), `phase`, `reason`, `rule`, `notify`, `session_id` and `prompt` for the next launch, `reset_at`, `question_ids`, `verdict`, `repair` (commit hash), `summary` (triage), `live`.

**`⛔` repair** (`repair_blocked`): main checkout on `main`, plan file clean and equal to `main`, row `🔄`; rewrites only the Status cell (`plan.set_status_cell`), commits only the plan file (`chore(plan): phase NN blocked (recorded by phx)`), pushes if `origin` exists. Otherwise `repair_skipped` with the reason.

**Triage** (`triage.summarize`): `haiku`, `--tools ""`, `--permission-mode default`, `--max-turns 1`, cwd = state dir, no `PHX_AUTO`; prompt = verdict report + the phase's last messages from its redacted transcript, marked as data; answer redacted and clipped to 150 words; transcript `sessions/<phase>-triage-<n>.jsonl`; cost and tokens in the `triage` event. Best effort: never raises.

## Phase 07: supervisor (`supervisor.py`, `locks.py`, `state.py`, `notify.py`, `vault.py`, `detach.py`, built)
```
phx run <repo>                       (cli._cmd_run: S1 checks, signal handlers → request_stop)
  │  --detach ─► detach.detach: systemd-run --user --unit phx-<repo> --collect … -- python -m phx run …
  ▼
Supervisor.run
  RunLock: $XDG_RUNTIME_DIR/phx/phx.lock + <repo-name>.lock (flock, JSON body, contract §8)
  state.json: refuse if paused (unless phx resume); carry sessions, wait, recoveries from the last run
  loop ─────────────────────────────────────────────────────────────────────────────┐
    load_plan + check_contract (first round: config from main, test-command warnings) │
    _select: --only NN → that phase or a refusal (other phases ignored, ADR-0036)  │
    _select: pending wait → 🔄 (check_resumable; --resume recorded session | fresh) │
             → ⛔ (pause if a question is open | fresh) → next_eligible → finished/pause
    Gate owner → pause · require_alias → pause on unknown model                      │
    _run_phase:                                                                       │
      capture_baseline → run_session(cancel=stop_event, on_start=record session ID)   │
      stopped? → end (phase stays 🔄)                                                 │
      handle_outcome → Decision                                                       │
        next_phase ─► notify, Gate review / --pause-after / --until / --max-phases ───┘
        pause      ─► end (notify: blocked + triage summary | failed | paused)
        wait       ─► _wait (wall-clock, 60 s steps; provider check every poll_interval_s;
                      probe at wake) ─► run_session(resume=session, continue prompt)
        resume_session / fresh_session ─► recoveries += 1, launch again
  _finish: state.json, run_end, notification, vault.append_summary, exit 0/1/3/4
```

| Module | Role |
|---|---|
| `locks.py` | `RunLock` (machine-wide `phx.lock` then `<repo-name>.lock`, exclusive `flock`, 2 s retry, one-line JSON body `pid`/`repo`/`started`/`phase`/`unit`, `update(phase=…)`, release truncates); `running(repo)` reads a held lock (shared probe, like the contract's shell check); `main_checkout`, `repo_name` (`git rev-parse --git-common-dir`). Files are never deleted. |
| `state.py` | `RunState` (run ID, status `running`/`waiting`/`paused`/`stopped`/`finished`/`failed`, PID, unit, phase, attempt, recoveries, session ID, last class, provider, heartbeat, `Wait`, `Pause`, `Progress` (Phase 12d: live session activity, optional), `sessions` phase → last PHX session, per-phase `PhaseTotals` sessions/tokens/cost/wait/outcome/wall time, totals, completed phases, end reason); `save_state` writes temp + fsync + rename, mode 0600. |
| `supervisor.py` | `Supervisor(repo, options=RunOptions(pause_after, max_phases, until, dry_run, resume), state_root, env, clock, notifier, unit, proc_root, exclude, triage, vault)`. `run()` → exit code. `request_stop()` from signal handlers. `Clock` protocol (`now`, `sleep(seconds, stop)`) so tests run waits on a fake clock. Dry run simulates completions without lock, state or launches. |
| `notify.py` | `Notifier.send(Note)`: `notify-send --app-name=phx --urgency=… --hint=boolean:suppress-sound:true`; skipped (logged) without display, bus or binary. Builders: `phase_complete`, `blocked`, `waiting`, `provider_switch`, `verification_failed`, `paused`, `finished`. |
| `vault.py` | `note_path` (CLAUDE.md on `main`: "Obsidian project note \`…\`"), `summary_line`, `append_line` (end of `## Log`, `updated:`), `append_summary` (atomic write; skipped and logged when no note or no Log section). |
| `detach.py` | `unit_name`, `detach_argv` (env allowlist, `KillMode=mixed`, `TimeoutStopSec=90`, `PHX_UNIT`), `detach` (waits up to 10 s for the lock). |
| `cli.py` | `run`/`resume`, `status` (`status_report`, all repos without an argument), `stop` (SIGTERM + wait for the lock), `log` (`-f`, `--json`, `-n`), `answer` (`answer_question`, `plan.set_question_status`). |

Phase 05/06 additions used here: `run_session(cancel=…, on_start=…)`; `classify(timed_out="stopped")` → `timeout` kind `stopped`; `plan.set_question_status`.

Test doubles: `tests/fakes/fake_agent.py` makes the fake `claude` a scripted phase agent (`PHX_FAKE_AGENT=<scenario.json>`: per phase a list of actions `complete`, `block:Q`, `limit[:s]`, `crash`, `hang`, `refuse`, `noop`; `probe` and `triage` keys) that claims, works in a worktree, merges or blocks for real; `tests/fakes/notify-send` records calls; `PHX_FAKE_PROVIDER_FILE` lets a test flip `ai-provider get` mid-wait.

## Phase 08: preflight (`preflight.py`, `prompts/PHX_preflight.md`, built)
```
phx preflight <repo>                    (cli._cmd_preflight; --dry-run, --check, --record)
  prepare: load_plan(main) → check_can_start (no supervisor lock, on main, no 🔄, something left)
           remaining phases → prompts from main → scan_leads (regex, no model call)
           relevant_questions (open, or deferred to a remaining phase) · freshness · gather_facts
           assemble_prompt = prompts/PHX_preflight.md + "Context for this run" → state/preflight/prompt-….md (0600)
  launch:  ai-provider run --model opus --session-id <uuid> --name "phx preflight <repo>"
             --append-system-prompt-file <prompt> "<kickoff>"     (interactive, cwd = main checkout,
           no PHX_AUTO, no ANTHROPIC_MODEL, Nick's own permission mode)
  session: asks Nick → plan (Owner questions, Gate column) + ADRs → docs(plan): phx preflight <TS>
           → phx preflight --record → .phx/preflight.json committed (chore(phx): record preflight <TS>)
  after:   preflight_end event with the record's freshness

phx run → Supervisor._loop first round → _check_preflight(plan) → warning | End(failed) with --require-preflight
```

| Piece | Role |
|---|---|
| `phase_fingerprint` / `plan_fingerprints` | sha256 of each row's definition: ID, name, model, dependencies, prompt path, and the Gate only when the column or prompt header sets it. Status is excluded, so completing phases never makes a preflight stale. |
| `check_freshness(plan, text)` → `Freshness` | `fresh`, `missing`, `stale` (rows added, removed or changed; plan file renamed; an open owner question the record never saw) or `invalid`; `rule` is `preflight_missing`, `preflight_stale` or `preflight_invalid`. |
| `scan_leads` | Joins hard-wrapped lines into paragraphs, splits sentences, tags them `publishing`, `ask`, `credential`, `spend`, `manual`, `risk`; ranks publishing/ask first; clips to 240 characters around the match. `suggest_gate` turns leads into a proposed Gate. |
| `assemble_prompt` | Static instructions plus the context: repo, contract, spec/decisions paths, previous preflight, remaining phases with current and suggested Gate, questions on file, up to 20 leads per phase, facts, the record command (`sys.executable -m phx … --record --session-id …`). |
| `prepare` / `launch` | Refusals, prompt file, argv and env (`build_env(auto=False)`); `launch` runs the session with inherited stdio and logs `preflight_launch` / `preflight_end`. |
| `record` / `build_record` | Writes `.phx/preflight.json` (`version`, `recorded`, `phx`, `plan_file`, `plan_hash`, `base_commit`, `covered`, `phases`, `questions`, `open_questions`, `unresolved`, `session_id`) from `main`, commits only that file, pushes when `origin` exists. |
| `base_prompt` | The packaged `phx/PHX_preflight.md` (wheel, via hatch `force-include`), else `prompts/PHX_preflight.md` of the editable checkout. |

Test double: the fake `claude` started without `-p` acts as the preflight session (`PHX_FAKE_EXPECT` asserts strings in the appended prompt, `PHX_FAKE_PREFLIGHT_RECORD=1` runs the record command, `PHX_FAKE_PROMPT_COPY` keeps the prompt).

## Phase 11: hardening (threat model `PHX_THREAT_MODEL.md`, ADR-0020, ADR-0021)
| Where | Behaviour |
|---|---|
| `redact.py` | Token shapes plus assignments to any upper-case `*TOKEN`, `*API_KEY`, `*SECRET` or `*PASSWORD` name, in shell, YAML, JSON and escaped-JSON forms. A name right after an escaped `\n` counts. Quotes are kept, so lines stay valid JSON, and redaction is idempotent. `tests/redaction_audit.py` scans output for leftovers. |
| `logging.EventLog` | A record that cannot be written (ENOSPC, short write) goes to the stderr mirror and increments `write_errors`; the run continues. |
| `state.save_state` | Full-write loop; on failure the temp file is removed and `OSError` raised; stale `.state.json.*.tmp` from a killed supervisor are removed after a successful save. `Supervisor._save` logs `state_write_failed` once (then `state_write_recovered`) and keeps state in memory. |
| `runner.run_session` | A failed transcript write closes the transcript (`transcript_write_failed`); the session continues. |
| `verify.run_command` | Each step runs in its own process group (`_run_group`); a timeout kills the group. `install_steps` / `suggest_test_command` turn tracked lockfiles into an install prefix. |
| `supervisor._dry_test_check` | `--dry-run` runs `run_tests` once on `main` (event `test_check`) and prints a suggestion on failure; `RunOptions.test_check`, CLI `--skip-test-check`. |
| `supervisor` resume | `_held_pause`: `phx resume` clears the pause only after the first round's startup checks pass; a refusal restores it (`pause_kept`). |
| `recover.phase_activity` | Also counts the latest `chore(plan): start\|resume phase NN` commit on `main`. |
| `recover.repair_blocked`, `cli.answer_question`, `preflight.record` | A failed commit restores the file's text (or removes a new record) rather than `git checkout`, which `index.lock` would also block. `record` refuses a symlinked `.phx/` or `preflight.json`. |
| `vault.append_summary` | The note must be absolute, `.md`, and resolve inside `vault_root()` (`$PHX_VAULT_ROOT`, default `~/Documents`). |
| `triage._data`, `preflight._quoted` | Repo text cannot close its `<<<…>>>` block or « » quote. Triage is told the clone has no installed dependencies. |

## Phase 12a: method package (`plugins/phased-project/`, ADR-0022, ADR-0024)
```
.claude-plugin/marketplace.json          marketplace "phasehypervisor" (owner antonizick), one plugin
plugins/phased-project/
├── .claude-plugin/plugin.json           name, version (= phx --version), MIT, homepage = getting-started guide
├── README.md
├── skills/phased-project/SKILL.md       the bootstrap skill (generic; settings from the user's CLAUDE.md)
├── skills/phased-project/templates/     CLAUDE, IMPLEMENTATION_PLAN, _shared-instructions, phase-command,
│                                        phase-add-command, phase-prompt, DECISIONS, spec-amendments,
│                                        change-request, vault-project-note
└── commands/phx.md                      /phx (status | run | resume | preflight)
examples/CLAUDE.user.md                  optional "Phased-project settings" section and standing rules
```
- **Settings, not paths.** Personal values come from an optional `## Phased-project settings` section in the user's global `~/.claude/CLAUDE.md` (`Owner`, `Work root`, `Vault root`, `Vault projects folder`, `Method note`, `OS modifications log`, `Reference implementation`, `Project aliases`). Templates carry `{{OWNER}}`, `{{OS_LOG}}`, `{{METHOD_LINK}}` and `{{VAULT_NOTE_PATH}}`, plus sections `{{#VAULT}}…{{/VAULT}}` / `{{^VAULT}}…{{/VAULT}}` (and the same for `OS_LOG`) that are kept or dropped by whether the setting exists. The agent running the skill fills them; `tests/plugin_render.py` is a reference renderer used only by tests.
- **Namespacing.** As a plugin, components are `/phased-project:phased-project` and `/phased-project:phx`; a manual copy or a symlink keeps `/phased-project` and `/phx`. Per-repo `/phase` and `/phase-add` are generated files and never namespaced.
- **Nick's install** is two symlinks into the main checkout (`~/.claude/skills/phased-project`, `~/.claude/commands/phx.md`), so the repo is the only copy (ADR-0023).
- **Guards.** `tests/test_plugin_package.py`: manifests, version match, every template renders with full and empty settings, deny-list over `plugins/`, `examples/` and the guide, contract lines fixed, the author's render equal to the pre-12a skill (fixtures in `tests/fixtures/skill_pre12a/`) except one explained line, and a fresh-`HOME` manual install that follows the guide's commands.

## Phase 12b: visual timeline (`scripts/phase_timeline.py`, ADR-0025, ADR-0027)
A skill component, not part of `phx`: `plugins/phased-project/skills/phased-project/scripts/phase_timeline.py`, copied into every repo as `scripts/phase_timeline.py` (this repo's copy is byte-identical). One stdlib file, Python ≥ 3.9, `git` only.
```
plan (working tree) ─┬─ phase table (ID, name, status)          ┌─ docs/<PREFIX>_TIMELINE.svg
                     └─ Phase Log (Timeline bullets, headings) ─┼─ plan:         ## Timeline block (image, Mermaid per session, table, totals)
git log HEAD ── claim / blocked / resume / merge / preflight  ──┼─ final report: same block, if it has the markers
                commits, offsets for zone names                  └─ vault note:   block without the image (--vault-note)
```
- **Model:** `PhaseRecord` (start, finish, merged, blocked/paused waits, claim) and `PlanningItem` (Phase 00, `Planning:` entries, `phx preflight` markers), each value tagged with its source and whether it is approximate. Source order: Timeline bullet, git, heading timestamp.
- **Brainstorm input (Phase 12j, ADR-0037):** `find_brainstorms` picks the sources (`--brainstorm`, else the plan's `**Brainstorm:**` header, else root Markdown files with "brainstorm" in the name, only inside the repo), `read_brainstorm` collects `**YYYY-MM-DD HH:MM[ TZ]**  <label>` entry headers, and `Builder.brainstorm_items` turns them into `PlanningItem`s per burst (pause over 90 minutes starts a new one) unless a hand-written brainstorm `Planning:` entry exists. A file with no stamps adds a "not shown" note. `phx.timeline._refresh` ignores untracked files and brainstorm paths when it checks that `main` is clean.
- **Axis:** activity spans merged into working sessions; gaps over `--gap-minutes` become breaks; session width ∝ √length. "As of" is the latest recorded event, so output is a function of repo state only.
- **Writes:** only between `<!-- phase-timeline:start … -->` and `<!-- phase-timeline:end -->`, via a temp file and `os.replace`. `--check` compares, `--print` writes the block to stdout. Exit 2 for a missing plan or markers, or markers before the phase table.
- **Rewritten history (Phase 12k, ADR-0038):** `timeline_drift` reads the plan's history once (`git log --reverse -p -U0`) and the uncommitted plan against `HEAD`; a change that alters the `finished`/`merged` times of more than one already-merged Timeline bullet (matched by its `started|reopened <TS> (claim commit <hash>)` prefix) is reported while a rewritten value is still there. `--check` exits 3 (`EXIT_DRIFT`); `--write` only warns. `phx.timeline.refresh` treats exit 3 like 1 and puts a `generator warning:` in its reason, which the supervisor logs.
- **Compatibility with `phx`:** the block sits after the phase table, its table has no `Status` column and it uses no `##`/`###` headings, so `plan.parse_phase_table` and `verify.phase_log_entries` read the same (tests; `phx plan` byte-identical on five repos).

## Phase 12d: run progress, live `phx status` and `phx watch` (`progress.py`, ADR-0028, built)
```
stream events ──► ProgressTracker.feed (pure parsing, never raises)   tool_use/tool_result trail,
                  per-message usage deduped by message id, result cost   redacted descriptions
        │
        ├─► run_session tick: on_progress(snapshot) every progress_interval_s or on a stage change
        │                    stall `warning` once per quiet spell (half the idle timeout)
        ├─► supervisor._progress: `progress` event (reason line + structured fields) → run.jsonl
        ├─► supervisor._heartbeat (30 s): state.progress = Progress.from_snapshot(tracker.snapshot())
        └─► phx status / phx watch read state.json: activity, stage, steps, tokens, cost,
            last-event age and the ETA (median of completed phases from the plan's Timeline
            bullets, else this run's wall times; always a range or "no estimate yet")
```
- **`progress.py`** is pure and stdlib-only: `ProgressTracker` (stage heuristic `starting`/`working`/`testing`/`finishing`/`unknown`; steps = completed `tool_result`s bucketed `edit`/`write`/`bash`/`read`/`grep`/`glob`/`other`), `plan_durations` (Phase Log Timeline bullets, blocked spans subtracted), `eta_text`/`median`, `progress_reason`/`progress_fields`, `fmt_dur`/`fmt_tokens`. A malformed event is ignored, never fatal; tool commands and text are redacted and truncated.
- **Hooks are optional:** `run_session(on_progress=None, tracker=None)` keeps every existing caller and test unchanged; the supervisor passes its tracker so `_heartbeat` can refresh `state.progress` through the existing save path (no second writer). `state.progress` is cleared when a session ends and set to "waiting for capacity" during a usage-limit wait.
- **`phx watch`** (`cli.py`): polls `state.json` and the lock every `WATCH_POLL_S` (5 s), redraws one line with `\r` (no cursor escapes), amber on a stall, normal lines for pause/wait transitions with the `phx resume`/`phx answer` hint, exits 0 on terminal states and Ctrl-C; `--json` prints one object per change. Pure helpers `watch_frame`, `watch_payload`, `watch_signature`, `watch_notice`.
- **Nothing else changes:** no LLM call anywhere (ADR-0001), no change to `recover.py`, `verify.py`, the contract or `session_end`, and desktop progress notifications stay out of scope (declined by Nick 2026-10-31 19:22 CDT).

## Phase 12f: resource report (`report/`, ADR-0032, ADR-0033, built)
```text
~/.local/state/phx/<repo>/run.jsonl  (read only; transcripts are never opened)
  └─► load.py    tolerant reader: drops rehearsals, skips symlinks, bad lines become warnings
  └─► model.py   extract(): one project's sessions and marks, chain state resolved first
                 build(): apply the window, then Totals per period, project, model, provider, phase
  └─► rules.py   THRESHOLDS plus R1..R8: pure functions, recommendations and "not enough data"
  └─► render.py  Section list → terminal and Markdown; schema 1 JSON; timestamped vault note
  └─► svg.py     four charts in the timeline's style
```
- **Attribution (ADR-0033).** A resumed session keeps its ID and reports running `cost_usd` and `usage.models`, so `extract()` charges each `session_end` the increase over its chain. This must run before any `--since` filter, or a window would treat a running total as new spend.
- **One `Totals` class** serves every grouping, so tables add up by construction. A session counts under its primary model (most tokens) for time and session count; tokens and cost go to the model that used them.
- **Output depends only on the logs.** "As of" is the newest record, not the clock, which is what makes SVG output byte-identical.
- **Boundaries.** No import of the runner or supervisor, no provider call, and nothing written under the state root (a test runs it on a read-only tree). Since Phase 12h a default run writes to the vault.

## Phase 12g: project summaries (`report/projects.py`, ADR-0034, built)
```text
Source list (from load.py)
  └─► find_repos()  latest run_start.repo, else $PHX_WORK_ROOT/<project>; checked against the root
  └─► gather()      one `git show` each of README.md and the plan on main
        ├─► describe()         first prose paragraph, cleaned, then capped
        ├─► parse_phase_table  names (no prompt reads, so not load_plan)
        ├─► parse_phase_log()  one span per phase; a small parser, not the timeline generator
        └─► merge_phases()     Report.sessions and marks plus the log, filtered like build()
  └─► report.summaries         render.py: Projects section; JSON `project_summaries`
```
- **Apart from the figures.** `model.build` stays pure and summaries attach to the `Report` after it, so no total, rule or chart can depend on repo text. `summaries is None` means `--no-repos`, and every output then matches a report without the section.
- **Untrusted text.** `clean()` (escapes, control and format characters, redaction) runs before the 300-character cap, so a cut cannot leave half a secret unredacted, and on everything before it is stored. `inert()` adds Markdown neutralisation at render time. Each paragraph is capped before the inline patterns run, which bounds them on hostile text.
- **An empty window is not always empty.** `_cmd_report` exits early with "no recorded runs" only if no project has a phase in the window either, so a window of manual work still reports.

## Phase 12h: saving by default (ADR-0035, built)
```text
_cmd_report: no output option and no --no-save
  └─► render.save_report(): one time stamp
        ├─► reserve_chart_folder()  mkdir without exist_ok: charts<YYYY-MM-DD-HHMM>, then -2, -3
        ├─► svg.write_charts()      the same function as --svg DIR
        └─► write_vault(charts=…)   the note embeds each chart under `## Charts`
```
- **Stdout does not change.** Saving reports on stderr, so `phx report > file` is unaffected.
- **Each part fails alone.** Unwritten charts are not embedded, and an unwritten note leaves its charts; the report prints either way.
- **Tests** cannot reach a real vault: an autouse fixture in `tests/conftest.py` points `PHX_VAULT_ROOT` at a path that does not exist.

## Interface with phase sessions
PHX and a phase session talk only through the repo and one line of output, defined in [PHX_AUTO_MODE_CONTRACT.md](PHX_AUTO_MODE_CONTRACT.md) (contract version 1, Phase 03):
- **In:** `/phase NN --auto` plus `PHX_AUTO=1`. The command must carry `PHX-CONTRACT: 1`.
- **Out:** the plan on `main` (`✅`, or `⛔` with an Owner question whose Status starts with `Open`), the phase branch/worktree, and a final `PHX-RESULT: {json}` line with status `complete`, `blocked` or `refused`. The line is a hint; verification decides.
- **Locks:** `${XDG_RUNTIME_DIR}/phx/phx.lock` and `<repo-name>.lock`, held with `flock` for the supervisor's life, so a manual `/phase` can see a running supervisor and stop. Its check ends with `echo PHX-CHECK-DONE` and fails closed (ADR-0020).

See [PHX_SPECIFICATION.md](PHX_SPECIFICATION.md) for the requirements behind each step and [PHX_DECISIONS.md](PHX_DECISIONS.md) for the decisions.
