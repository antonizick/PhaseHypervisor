# PHX: PhaseHypervisor Implementation Plan

**Spec:** [`docs/PHX_SPECIFICATION.md`](docs/PHX_SPECIFICATION.md). **Decisions:** [`docs/PHX_DECISIONS.md`](docs/PHX_DECISIONS.md). **Agent rules:** [`CLAUDE.md`](CLAUDE.md). **Shared phase instructions:** [`prompts/PHX_shared-instructions.md`](prompts/PHX_shared-instructions.md)
**Last updated:** 2026-11-26 13:42 CST (phase 12k complete)

> ⚠️ **Mandatory:** every agent that works on this project keeps this file accurate. **Before doing any other work, set your phase to `🔄 In progress` and commit that change to `main`** (claim protocol: `prompts/PHX_shared-instructions.md` §1a). Other agents read this table from `main`. At the end, set it to `✅ Complete` or `⛔ Blocked` and add a Phase Log entry. See `CLAUDE.md`.

## How to run a phase
Open Claude Code in `/home/nick/Work/PhaseHypervisor` and type one of:
- `/phase`: run the next eligible phase. It checks dependencies, tells you if you're on the wrong model, resumes an `In progress` phase, and asks about any open questions it needs.
- `/phase NN`: run a specific phase.
- `/phase status`: show progress and what's next, without doing any work.
- `/phase-add [after NN] <request or file>`: plan a new lettered phase (`07a`) from a change request. No product work, no claim.

Completed phases are merged into `main` and pushed by the agent (ADR-0004). Review the agent's close-out summary.

Each phase is claimed by a `chore(plan): start phase NN` commit on `main` and runs in its own worktree, `../PhaseHypervisor-phase-NN`. `/phase status` flags any branch or worktree whose row is not `🔄 In progress`.

**PHX is optional (ADR-0011):** `/phase` keeps working by hand exactly as before; hands-off runs are opt-in, and you can switch between the two at any phase boundary.

**Serial by decision (ADR-0007):** run one phase at a time, in ID order. Phase 03 has no code dependency on 02 and could technically run alongside it, but don't. **Dogfooding:** once Phase 07 is complete, the remaining phases may be run by `phx run /home/nick/Work/PhaseHypervisor` instead of `/phase` (Phase 10 does this deliberately).

**Gate column (spec R12):** `auto` = may run unattended; `review` = pause for Nick after it; `owner` = Nick starts it.

**Status values:** ⬜ Not started · 🔄 In progress · ⛔ Blocked · ✅ Complete. Always write the icon **and** the word.

## Phases

| Phase | Phase Name | Phase Purpose | AI Model to Use | Depends on | Status | Prompt to Initiate This Phase | Gate |
|---|---|---|---|---|---|---|---|
| 00 | Planning & spec refinement | Capture Nick's request and answers, resolve decisions, write the spec, ADRs, this plan and the phase prompts | Opus 5.5 | none | ✅ Complete | n/a (planning session) | owner |
| 01 | Repository foundation & governance | GitHub-ready repo: LICENSE, NOTICE, README, SECURITY, CONTRIBUTING, CoC, CHANGELOG, THIRD_PARTY_NOTICES, ignore files, .editorconfig, .github/, docs skeleton, private GitHub remote | Sonnet 5.5 | 00 | ✅ Complete | [PHX_phase-01-repo-foundation.md](prompts/PHX_phase-01-repo-foundation.md) | auto |
| 02 | Python scaffold, CLI skeleton & CI | uv project, stdlib-only `phx` package and `phx` entry point with subcommand stubs, logging/redaction core, state paths, pytest/ruff/mypy, CI, pre-commit secret scan | Sonnet 5.5 | 01 | ✅ Complete | [PHX_phase-02-python-scaffold.md](prompts/PHX_phase-02-python-scaffold.md) | auto |
| 03 | Hands-off `/phase` contract & standing rules | Define `/phase NN --auto` / `PHX_AUTO=1`, block-with-question, `PHX-RESULT` line, Gate column, risk-stop rule and new git/GitHub authority; update the `phased-project` skill templates and playbook note | Opus 5.5 | 01 | ✅ Complete | [PHX_phase-03-auto-phase-contract.md](prompts/PHX_phase-03-auto-phase-contract.md) | review |
| 04 | Plan parser & eligibility engine | Parse prefixed and legacy plans: rows, lettered IDs, ordering, deps, status, model→alias, gates, owner questions, test command; drift detection vs branches/worktrees; fixtures from MM3, CL, OCC, YTPL2 | Opus 5.5 | 02, 03 | ✅ Complete | [PHX_phase-04-plan-parser.md](prompts/PHX_phase-04-plan-parser.md) | auto |
| 05 | Session runner & exit classifier | Launch via `ai-provider run -p` with model alias, bypass permissions, session IDs, stream-json capture; token/cost accounting; exit classification incl. usage limits (verify ADR-0009); fake `claude` for tests | Opus 5.5 | 02 | ✅ Complete | [PHX_phase-05-session-runner.md](prompts/PHX_phase-05-session-runner.md) | auto |
| 06 | Verifier & recovery | Post-phase independent checks (spec R6), blocked-status repair, retry/resume policy, stale-claim and orphan-worktree handling, haiku triage summary | Opus 5.5 | 04, 05 | ✅ Complete | [PHX_phase-06-verifier-recovery.md](prompts/PHX_phase-06-verifier-recovery.md) | auto |
| 07 | Supervisor loop, state & notifications | `phx run / status / resume / stop / log / answer`, locks, `state.json`, usage-limit waits with provider re-check, `--pause-after`, gates, notify-send, `--detach` via systemd-run, vault run summary, OSMods doc | Opus 5.5 | 06 | ✅ Complete | [PHX_phase-07-supervisor.md](prompts/PHX_phase-07-supervisor.md) | review |
| 08 | Preflight question sweep | `phx preflight`: one interactive strongest-model session that reads the remaining phases, asks Nick everything foreseeable, checks prerequisites, sets gates, records answers/ADRs and commits; staleness check in `phx run` | Opus 5.5 | 07 | ✅ Complete | [PHX_phase-08-preflight.md](prompts/PHX_phase-08-preflight.md) | auto |
| 09 | Roll out to existing projects | Apply the Phase 03 contract and ADR-0004 rules to MM3, CL, OCC and YTPL2 (only when idle), add Gate columns, `phx` user-level slash command, skill "Running hands-off" section | Sonnet 5.5 | 03, 07 | ✅ Complete | [PHX_phase-09-rollout.md](prompts/PHX_phase-09-rollout.md) | review |
| 10 | Pilot runs & tuning | Dry run on fixtures; a real hands-off run of a throwaway 3-phase sample plan (forced block, resume, simulated limit); one real plan per owner question 2; measure tokens and time; fix what the pilots expose | Opus 5.5 | 08, 09 | ✅ Complete | [PHX_phase-10-pilot-runs.md](prompts/PHX_phase-10-pilot-runs.md) | review |
| 11 | Hardening, security review & QA | Threat model (bypass permissions, injection via repo text, secrets in logs, lock races), scanners, coverage, failure-injection tests, docs pass, close all follow-ups | Opus 5.5 | 10 | ✅ Complete | [PHX_phase-11-hardening-qa.md](prompts/PHX_phase-11-hardening-qa.md) | auto |
| 12 | Release v0.1.0 | Final docs, CHANGELOG, version and tag, push to the private GitHub repo, final report with timeline, MVP sign-off; making the repo public or a GitHub release stops for Nick | Sonnet 5.5 | 11 | ✅ Complete | [PHX_phase-12-release.md](prompts/PHX_phase-12-release.md) | review |
| 12a | Shareable method package | Make the repo the single source of the `phased-project` skill and `/phx` command: generic (no personal paths, optional settings in the user's CLAUDE.md), shipped as a Claude Code plugin from a marketplace in this repo plus a manual-copy fallback; public getting-started guide on how the method, `/phase`, `/phase-add` and `phx` fit together; Nick's install switched to the repo copy | Opus 5.5 | 12 | ✅ Complete | [PHX_phase-12a-shareable-method-package.md](prompts/PHX_phase-12a-shareable-method-package.md) | review |
| 12b | Visual project timeline | Stdlib generator `scripts/phase_timeline.py` in the `phased-project` skill: reads the phase table, Phase Log Timeline bullets and git, writes `docs/<PREFIX>_TIMELINE.svg` (collapsed idle gaps, planning lane, hatched blocked spans) and a marked Markdown block (image, Mermaid gantt per session, summary table) into the plan, final report and vault note; regenerated on `main` at close-out, block, resume and `/phase-add`; templates, migration recipe, PHX's own plan and final report; preview approved by Nick | Opus 5.5 | 12a | ✅ Complete | [PHX_phase-12b-visual-timeline.md](prompts/PHX_phase-12b-visual-timeline.md) | review |
| 12c | Timeline rollout to existing projects | Apply 12b's recipe to MM3, CL, OCC and YTPL2 (idle repos only): script, markers, maintenance lines, generated block in plan, final report and vault note, one adoption commit and ADR each; `phx plan` unchanged | Sonnet 5.5 | 12b | ✅ Complete | [PHX_phase-12c-timeline-rollout.md](prompts/PHX_phase-12c-timeline-rollout.md) | auto |
| 12d | Run progress heartbeat, `phx status` and `phx watch` | Close the feedback loop on a long run: a `progress` event in `run.jsonl` at most every `progress_interval_s` (default 5 min) and at once on a stage change, derived from stream events the runner already parses at zero token cost; a `progress` block in `state.json`; live activity, step counts, tokens, cost, last-event age and an honest ETA in `phx status`; a new `phx watch` that redraws one line in place and warns amber before the idle timeout; no desktop progress notifications (declined) | Opus 5.5 | 12c | ✅ Complete | [PHX_phase-12d-progress-heartbeat.md](prompts/PHX_phase-12d-progress-heartbeat.md) | review |
| 12e | README benefits and examples | Rewrite the public README's opening around why to use PHX: accurate documentation, quick-reference status charts and the timeline with planning, idle gaps and blocked spans, shown with an unedited snapshot of P11's real timeline and a real status-table excerpt; tighten the rest, render it, push and confirm on github.com | Sonnet 5.5 | 12d | ✅ Complete | [PHX_phase-12e-readme-benefits.md](prompts/PHX_phase-12e-readme-benefits.md) | review |
| 12f | `phx report`: resource trends and optimization recommendations | Add `phx report [<repo>…] [--all] [--by period] [--since/--until] [--json] [--markdown] [--svg DIR] [--vault]`: a read-only aggregation of every project's `run.jsonl` (time, waits, tokens by kind, list-price cost, per-model and per-provider use, completions, retries, timeouts) into period trends with change vs the previous period and efficiency ratios, plus deterministic, evidence-cited optimization recommendations (cost concentration, non-completing spend, model fit, cache efficiency, waits, timeouts, trends); no LLM call, manual sessions stated as unmeasured, synthetic public examples, README sentence corrected | Opus 5.5 | 12e | ✅ Complete | [PHX_phase-12f-resource-report.md](prompts/PHX_phase-12f-resource-report.md) | review |
| 12g | `phx report` project summaries for the period | Add a Projects section to `phx report`: each project's description, extracted from the README opening on `main`, and the phases active in the window with their plan names, from `phx` sessions and from Phase Log Timeline bullets (manual phases tagged as time only); untrusted repo text sanitised, resource totals unchanged, `--no-repos` for logs-only output, no LLM | Opus 5.5 | 12f | ✅ Complete | [PHX_phase-12g-project-summaries.md](prompts/PHX_phase-12g-project-summaries.md) | review |
| 12h | `phx report` saves a vault note and charts by default | A run with no output option also writes the timestamped vault note and the charts, in a `charts<YYYY-MM-DD-HHMM>` folder beside it, embedded in the note; filtered views save too, explicit `--json`, `--markdown`, `--svg` or `--vault` do only what they say, `--no-save` prints only; tests isolated from the real vault first; read-only claims corrected | Opus 5.5 | 12g | ✅ Complete | [PHX_phase-12h-report-default-save.md](prompts/PHX_phase-12h-report-default-save.md) | review |
| 12i | `phx run --only NN` (one named phase) | Run exactly one named phase with all of PHX's locks, waits, verification and notices, ignoring other phases' states; refuse an unknown, complete, dependency-blocked, question-blocked or owner-gated phase; end the run after it. Needed by Lucent2 Phase 20k (self-improvement) | Opus 5.5 | 12h | ✅ Complete | [PHX_phase-12i-run-only.md](prompts/PHX_phase-12i-run-only.md) | auto |
| 12j | Brainstorm capture across the method, timeline and PHX | Treat a root brainstorming document as a first-class input: the timeline generator draws its sessions in the Planning lane from the entry stamps; `/phased-project` traces its items into the spec, Phase Log and vault note; `/phase-add`, `/phase` and `phx preflight` read the trace; `phx`'s timeline refresh ignores untracked and brainstorm files | Opus 5.5 | 12i | ✅ Complete | [PHX_phase-12j-brainstorm-capture.md](prompts/PHX_phase-12j-brainstorm-capture.md) | review |
| 12k | Timeline guard against rewritten merged-phase times | `phase_timeline.py --check` exits 3 when one change rewrote the finished or merged times of several already-merged phases (as Lucent2's 20x close-out did to 41), naming the phases and commit; the method tells agents never to search-and-replace Phase Log timestamps | Opus 5.5 (`/model claude-opus-5-5`) | 12j | ✅ Complete | [12k](prompts/PHX_phase-12k-timeline-rewrite-guard.md) | review |

## Timeline
Generated by `scripts/phase_timeline.py` from the Phase Log and git; refreshed on `main` at every close-out, block, resume and `/phase-add` (`prompts/PHX_shared-instructions.md` §4a). Do not edit between the markers.

<!-- phase-timeline:start (generated by scripts/phase_timeline.py; do not edit) -->
![PHX timeline](docs/PHX_TIMELINE.svg)

*Generated from the Phase Log Timeline bullets and git, as of 2026-11-26 13:33 CST. ≈ marks a time inferred from git or a heading. Idle gaps over 60 min start a new chart below and are collapsed in the image. Regenerate with `python3 scripts/phase_timeline.py --write`; do not edit by hand.*

```mermaid
gantt
    title PHX session 1, 2026-10-26 08:27 to 10:23 CDT
    dateFormat YYYY-MM-DD HH:mm
    axisFormat %H:%M
    section Planning
    Planning & spec refinement :done, p00, 2026-10-26 08:27, 2026-10-26 08:35
    section Phases
    01 Repository foundation & governance :done, p01s1, 2026-10-26 08:50, 2026-10-26 08:51
    02 Python scaffold, CLI skeleton & CI :done, p02s1, 2026-10-26 08:53, 2026-10-26 08:57
    03 Hands-off /phase contract & standing rules :done, p03s1, 2026-10-26 08:58, 2026-10-26 09:06
    04 Plan parser & eligibility engine :done, p04s1, 2026-10-26 09:09, 2026-10-26 09:24
    05 Session runner & exit classifier :done, p05s1, 2026-10-26 09:27, 2026-10-26 10:23
```

```mermaid
gantt
    title PHX session 2, 2026-10-26 15:16 to 23:46 CDT
    dateFormat YYYY-MM-DD HH:mm
    axisFormat %H:%M
    section Phases
    06 Verifier & recovery :done, p06s2, 2026-10-26 15:16, 2026-10-26 15:37
    07 Supervisor loop, state & notifications :done, p07s2, 2026-10-26 16:08, 2026-10-26 16:33
    08 Preflight question sweep :done, p08s2, 2026-10-26 16:43, 2026-10-26 17:01
    09 Roll out to existing projects :done, p09s2, 2026-10-26 17:08, 2026-10-26 17:17
    10 Pilot runs & tuning :done, p10s2, 2026-10-26 17:35, 2026-10-26 22:22
    11 Hardening, security review & QA :done, p11s2, 2026-10-26 23:03, 2026-10-26 23:46
```

```mermaid
gantt
    title PHX session 3, 2026-10-27 04:34 to 05:47 CDT
    dateFormat YYYY-MM-DD HH:mm
    axisFormat %H:%M
    section Planning
    +12a Phase 12a inserted :done, plan1, 2026-10-27 05:11, 2026-10-27 05:16
    phx preflight :milestone, pf064a25a, 2026-10-27 05:28, 0m
    section Phases
    12 Release v0.1.0 :done, p12s3, 2026-10-27 04:34, 2026-10-27 04:40
    12a Shareable method package :done, p12as3, 2026-10-27 05:31, 2026-10-27 05:47
```

```mermaid
gantt
    title PHX session 4, 2026-10-31 10:00 to 11:30 CDT
    dateFormat YYYY-MM-DD HH:mm
    axisFormat %H:%M
    section Planning
    +12b, 12c Phases 12b and 12c inserted :done, plan2, 2026-10-31 10:00, 2026-10-31 10:06
    phx preflight :milestone, pfe4af278, 2026-10-31 10:21, 0m
    section Phases
    12b Visual project timeline :done, p12bs4, 2026-10-31 10:27, 2026-10-31 11:20
    12b blocked :crit, p12bw1s4, 2026-10-31 10:53, 2026-10-31 11:18
    12c Timeline rollout to existing projects :done, p12cs4, 2026-10-31 11:26, 2026-10-31 11:30
```

```mermaid
gantt
    title PHX session 5, 2026-10-31 19:20 to 20:28 CDT
    dateFormat YYYY-MM-DD HH:mm
    axisFormat %H:%M
    section Planning
    +12d Phase 12d inserted :done, plan3, 2026-10-31 19:20, 2026-10-31 19:26
    section Phases
    12d Run progress heartbeat, phx status and phx watch :done, p12ds5, 2026-10-31 19:34, 2026-10-31 20:28
```

```mermaid
gantt
    title PHX session 6, 2026-11-05 02:24 to 06:35 CST
    dateFormat YYYY-MM-DD HH:mm
    axisFormat %H:%M
    section Planning
    +12e Phase 12e inserted :done, plan4, 2026-11-05 02:24, 2026-11-05 02:28
    +12f Phase 12f inserted :done, plan5, 2026-11-05 03:30, 2026-11-05 04:05
    +12g Phase 12g inserted :done, plan6, 2026-11-05 05:19, 2026-11-05 05:21
    +12h Phase 12h inserted :done, plan8, 2026-11-05 06:24, 2026-11-05 06:26
    section Phases
    12e README benefits and examples :done, p12es6, 2026-11-05 02:35, 2026-11-05 02:45
    12f phx report - resource trends and optimization recommendations :done, p12fs6, 2026-11-05 04:38, 2026-11-05 04:58
    12g phx report project summaries for the period :done, p12gs6, 2026-11-05 05:23, 2026-11-05 05:41
    12h phx report saves a vault note and charts by default :done, p12hs6, 2026-11-05 06:27, 2026-11-05 06:35
```

```mermaid
gantt
    title PHX session 7, 2026-11-09 17:39 to 17:40 CST
    dateFormat YYYY-MM-DD HH:mm
    axisFormat %H:%M
    section Planning
    +12i Phase 12i inserted :done, plan7, 2026-11-09 17:39, 2026-11-09 17:40
```

```mermaid
gantt
    title PHX session 8, 2026-11-09 18:48 to 18:55 CST
    dateFormat YYYY-MM-DD HH:mm
    axisFormat %H:%M
    section Phases
    12i phx run --only NN (one named phase) :done, p12is8, 2026-11-09 18:48, 2026-11-09 18:55
```

```mermaid
gantt
    title PHX session 9, 2026-11-15 07:36 to 07:51 CST
    dateFormat YYYY-MM-DD HH:mm
    axisFormat %H:%M
    section Planning
    +12j Phase 12j inserted :done, plan9, 2026-11-15 07:36, 2026-11-15 07:39
    section Phases
    12j Brainstorm capture across the method, timeline and PHX :done, p12js9, 2026-11-15 07:39, 2026-11-15 07:51
```

```mermaid
gantt
    title PHX session 10, 2026-11-26 13:32 to 13:33 CST
    dateFormat YYYY-MM-DD HH:mm
    axisFormat %H:%M
    section Planning
    +12k Phase 12k inserted :done, plan10, 2026-11-26 13:32, 2026-11-26 13:33
    section Phases
    12k Timeline guard against rewritten merged-phase times :active, p12ks10, 2026-11-26 13:33, 2026-11-26 13:34
```

| Phase | Name | Started | Finished | Merged | Active | Blocked | Claim |
|---|---|---|---|---|---:|---:|---|
| 00 | Planning & spec refinement | 2026-10-26 08:27 CDT | 08:35 |  | 8 m |  | n/a |
| +12a | Phase 12a inserted | 2026-10-27 05:11 CDT | 05:16 |  | 5 m |  | n/a |
| plan | phx preflight | 2026-10-27 05:28 CDT |  |  |  |  | n/a |
| +12b, 12c | Phases 12b and 12c inserted | 2026-10-31 10:00 CDT | 10:06 |  | 6 m |  | n/a |
| plan | phx preflight | 2026-10-31 10:21 CDT |  |  |  |  | n/a |
| +12d | Phase 12d inserted | 2026-10-31 19:20 CDT | 19:26 |  | 6 m |  | n/a |
| +12e | Phase 12e inserted | 2026-11-05 02:24 CST | 02:28 |  | 4 m |  | n/a |
| +12f | Phase 12f inserted | 2026-11-05 03:30 CST | 04:05 |  | 35 m |  | n/a |
| +12g | Phase 12g inserted | 2026-11-05 05:19 CST | 05:21 |  | 2 m |  | n/a |
| +12h | Phase 12h inserted | 2026-11-05 06:24 CST | 06:26 |  | 2 m |  | n/a |
| +12i | Phase 12i inserted | 2026-11-09 17:39 CST | 17:40 |  | 1 m |  | n/a |
| +12j | Phase 12j inserted | 2026-11-15 07:36 CST | 07:39 |  | 3 m |  | n/a |
| +12k | Phase 12k inserted | 2026-11-26 13:32 CST | 13:33 |  | 1 m |  | n/a |
| 01 | Repository foundation & governance | 2026-10-26 08:50 CDT | 08:51 | 08:51 | 1 m |  | `792294d` |
| 02 | Python scaffold, CLI skeleton & CI | 2026-10-26 08:53 CDT | 08:57 | 08:57 | 4 m |  | `462d097` |
| 03 | Hands-off `/phase` contract & standing rules | 2026-10-26 08:58 CDT | 09:06 | 09:06 | 8 m |  | `a7d072b` |
| 04 | Plan parser & eligibility engine | 2026-10-26 09:09 CDT | 09:24 | 09:24 | 15 m |  | `ee4491c` |
| 05 | Session runner & exit classifier | 2026-10-26 09:27 CDT | 10:23 | 10:23 | 56 m |  | `7ecc3a4` |
| 06 | Verifier & recovery | 2026-10-26 15:16 CDT | 15:37 | 15:37 | 21 m |  | `81e5199` |
| 07 | Supervisor loop, state & notifications | 2026-10-26 16:08 CDT | 16:33 | 16:33 | 25 m |  | `38ca68a` |
| 08 | Preflight question sweep | 2026-10-26 16:43 CDT | 17:01 | 17:01 | 18 m |  | `6fa55bb` |
| 09 | Roll out to existing projects | 2026-10-26 17:08 CDT | 17:17 | 17:17 | 9 m |  | `661c1bf` |
| 10 | Pilot runs & tuning | 2026-10-26 17:35 CDT | 22:22 | 22:22 | 4 h 47 m |  | `040388b` |
| 11 | Hardening, security review & QA | 2026-10-26 23:03 CDT | 23:46 | 23:46 | 43 m |  | `45f24e0` |
| 12 | Release v0.1.0 | 2026-10-27 04:34 CDT | 04:40 | 04:42 | 6 m |  | `2d55bfb` |
| 12a | Shareable method package | 2026-10-27 05:31 CDT | 05:47 | 05:47 | 16 m |  | `76f9f5e` |
| 12b | Visual project timeline | 2026-10-31 10:27 CDT | 11:20 | 11:20 | 28 m | 25 m | `747de43` |
| 12c | Timeline rollout to existing projects | 2026-10-31 11:26 CDT | 11:30 | 11:30 | 4 m |  | `23ef332` |
| 12d | Run progress heartbeat, `phx status` and `phx watch` | 2026-10-31 19:34 CDT | 20:28 | 20:28 | 54 m |  | `56308ba` |
| 12e | README benefits and examples | 2026-11-05 02:35 CST | 02:45 | 02:45 | 10 m |  | `03b2394` |
| 12f | `phx report`: resource trends and optimization recommendations | 2026-11-05 04:38 CST | 04:58 | 04:58 | 20 m |  | `54989ce` |
| 12g | `phx report` project summaries for the period | 2026-11-05 05:23 CST | 05:41 | 05:41 | 18 m |  | `7887915` |
| 12h | `phx report` saves a vault note and charts by default | 2026-11-05 06:27 CST | 06:35 | 06:35 | 8 m |  | `4f95358` |
| 12i | `phx run --only NN` (one named phase) | 2026-11-09 18:48 CST | 18:55 | 18:55 | 7 m |  | `174764f` |
| 12j | Brainstorm capture across the method, timeline and PHX | 2026-11-15 07:39 CST | 07:51 | 07:51 | 12 m |  | `4b42450` |
| 12k | Timeline guard against rewritten merged-phase times | 2026-11-26 13:33 CST | (in progress) |  | < 1 m so far |  | `fd8c901` |

**Totals:** elapsed 31 d 6 h (first recorded start to 2026-11-26 13:33 CST) · active phase time 11 h 10 m (sum over phases) · blocked or paused 25 m · idle 30 d 11 h in 9 gap(s) over 60 min.
<!-- phase-timeline:end -->

### Model rationale
- **Opus 5.5** (`/model claude-opus-5-5`): the `/phase` contract and skill changes (every future project depends on them), plan parsing, process supervision and exit classification, verification and recovery logic, the supervisor state machine, preflight prompt design, the pilots and the security review.
- **Opus 5.5** also for 12a: it rewrites the skill and command templates every future project (Nick's and other users') is generated from, and switches Nick's live install.
- **Opus 5.5** for 12b: time-zone-aware parsing of messy legacy logs with git fallbacks, a deterministic SVG renderer with real design work, and template changes every future project inherits. **Sonnet 5.5** for 12c: a mechanical rollout of an already-written recipe, like Phase 09.
- **Opus 5.5** for 12d: a new stream-event model feeding two surfaces (`state.json` and a live view) with a stall heuristic and an honest ETA, where a wrong "all is well" signal is worse than none; the supervisor and runner hot paths must stay behaviourally identical, which needs judgement rather than mechanics.
- **Opus 5.5** for 12f: aggregation over messy real logs where a double count, a null treated as zero or a wrong period boundary silently corrupts every trend, plus recommendation rules where wrong advice is worse than none, and a deterministic SVG renderer.
- **Opus 5.5** for 12g: untrusted repo text reaching a terminal and a vault note, time-zone-aware windows across two sources, and a guarantee that resource totals do not move.
- **Opus 5.5** for 12h: a default that now writes into Nick's real vault, where one missed test isolation pollutes it, plus no-overwrite rules across two outputs and partial-failure handling.
- **Opus 5.5** for 12i: supervisor selection, where a wrong pick runs the wrong phase unattended, with refusals that must hold across every plan state and no change to today's behaviour.
- **Opus 5.5** for 12j: a change to the skill and commands every future project inherits, plus parsing of messy timestamped transcripts, with a hard rule that existing projects' timeline output stays byte-identical.
- **Opus 5.5** for 12k: a check every project's agents will trust, over git history parsing, that must catch a mass rewrite without flagging legitimate single-phase fixes.
- **Sonnet 5.5** (`/model claude-sonnet-5-5`): repository governance, the scaffold, mechanical rollout of an already-specified contract to four repos and the release, and 12e: well-specified public documentation with no code.

### Dependency graph
```
00 ─► 01 ─┬─► 02 ─┬─► 04 ─┐
          │       └─► 05 ─┴─► 06 ─► 07 ─┬─► 08 ─┐
          └─► 03 ──► 04                 └─► 09 ─┴─► 10 ─► 11 ─► 12
                └──────────────────────────► 09
12 ─► 12a   (post-release: shareable method package)
12a ─► 12b ─► 12c   (visual project timeline; 12c retrofits MM3, CL, OCC, YTPL2)
12c ─► 12d   (run progress heartbeat, live `phx status`, `phx watch`)
12d ─► 12e   (README benefits and real examples)
12e ─► 12f   (`phx report`: resource trends and recommendations)
12f ─► 12g   (`phx report`: project summaries for the period)
12g ─► 12h   (`phx report`: saves a vault note and charts by default)
12h ─► 12i   (`phx run --only NN`: one named phase, for Lucent2 self-improvement)
12i ─► 12j   (brainstorm documents captured by the skill, commands, timeline and PHX)
12j ─► 12k   (timeline guard: rewritten merged-phase times fail `--check`)
```
Run serially in ID order (ADR-0007).

### Definition of done (checked in Phase 12; evidence in `docs/PHX_FINAL-REPORT.md` §2)
- [x] `phx preflight <repo>` asks foreseeable questions once and records them in the plan and ADRs.
- [x] `phx run <repo>` runs every remaining `auto` phase of a plan serially, each on its listed model via `ai-provider`, with no human input, and verifies each one independently.
- [x] `phx run` resumes a plan already underway (manual or PHX-started), including a `🔄` phase.
- [x] A blocked phase records its question, notifies Nick, and continues after `phx answer` + `phx resume`.
- [x] A Pro usage limit is detected, logged, waited out and resumed in the same session; toggling to OpenRouter during the wait resumes at once.
- [x] Supervisor costs zero tokens; per-phase token/cost totals are logged; triage uses haiku only on failures.
- [x] `run.jsonl` explains every decision; secrets are redacted (tested).
- [x] `--detach` survives closing the terminal; `phx stop` stops cleanly.
- [x] Skill templates, playbook note and MM3/CL/OCC/YTPL2 carry the auto-mode contract and ADR-0004 rules.
- [x] With auto mode off, `/phased-project`, `/phase` and `/phase-add` behave exactly as before (ADR-0011); a plan can be handed manual → PHX → manual without problems.
- [x] Tests, lint, type checks pass in CI; repo pushed to a private GitHub repo.

## Owner questions
| # | Question | Status / proposed default | Needed by |
|---|---|---|---|
| 1 | Licence for PHX | Decided 2026-10-26 08:41 CDT: MIT | Phase 01 |
| 2 | Which real plan to pilot hands-off after the sample plan | Decided 2026-10-26 17:46 CDT: YTPL2 Phase 03 (Domain core, exports & FakeYouTube), `--max-phases 1`. Real preflights only for the pilot repos (PXP sample, YTPL2); other migrated repos get dry runs only | Phase 10 |
| 3 | Provider and usage-limit behaviour | Decided 2026-10-26 08:35 CDT: follow `ai-provider`; wait, notify, auto-resume (ADR-0005, ADR-0006) | Phase 05 |
| 5 | Is PHX optional or a replacement? | Decided 2026-10-26 08:41 CDT: additive and opt-in; manual `/phased-project` and `/phase` stay fully supported (ADR-0011) | Phase 03 |
| 4 | Git/GitHub authority and reach | Decided 2026-10-26 08:35 CDT: push/merge/private repos freely, all phased projects (ADR-0004) | Phase 03 |
| 6 | May Phase 12a switch Nick's live `~/.claude` install to the repo copy hands-off? | Decided 2026-10-27 05:28 CDT: Yes: symlink `~/.claude/skills/phased-project` and `~/.claude/commands/phx.md` into the main checkout, after timestamped backups and only if the task 8 regression diff is clean; otherwise block-with-question (ADR-0023) (phx preflight) | Phase 12a |
| 7 | May Phase 12a add a "Phased-project settings" section with Nick's real values to his global `~/.claude/CLAUDE.md`? | Decided 2026-10-27 05:28 CDT: Yes, append-only after a backup; existing rules stay word for word (ADR-0023) (phx preflight) | Phase 12a |
| 8 | Public author/owner metadata in the plugin and marketplace manifests | Decided 2026-10-27 05:28 CDT: GitHub handle `antonizick` and its URL only; no full name, no email (fits the deny-list as written) (ADR-0023) (phx preflight) | Phase 12a |
| 9 | How far may Phase 12a test `uv tool install git+https://github.com/antonizick/PhaseHypervisor`? | Decided 2026-10-27 05:28 CDT: Only with `HOME`, `UV_TOOL_DIR` and `UV_TOOL_BIN_DIR` pointed at a scratch directory (network allowed); Nick's editable `phx` install is not touched (ADR-0023) (phx preflight) | Phase 12a |
| 10 | Version numbers in Phase 12a | Decided 2026-10-27 05:28 CDT: Ship at 0.1.0 under CHANGELOG `[Unreleased]`. Only if Nick says yes to tagging at close-out: one commit bumping `pyproject.toml`, `plugin.json` and CHANGELOG to 0.2.0, then the tag (ADR-0023) (phx preflight) | Phase 12a |
| 11 | Tag scheme offered at Phase 12a close-out | Decided 2026-10-27 05:28 CDT: `v0.2.0` repo tag only (matching `v0.1.0`); no `claude plugin tag`. The tag and any GitHub Release still need Nick's yes at close-out (ADR-0004, ADR-0023) (phx preflight) | Phase 12a |
| 12 | If plugin skills and commands are always namespaced | Decided 2026-10-27 05:28 CDT: Accept and document: plugin users type the namespaced names, the guide lists both forms, manual copy and Nick's symlinks keep the short names (ADR-0023) (phx preflight) | Phase 12a |
| 13 | Phase 12b task 8: how does a hands-off run handle the preview approval? | Decided 2026-10-31 10:21 CDT: Block-with-question once, after the previews are rendered and self-reviewed, with the PNG paths and the PHX Mermaid block in the question. Nick's answer approves or lists changes; the resumed session applies the changes and proceeds without blocking again unless the answer says "show me again" (ADR-0026) (phx preflight) | Phase 12b |
| 14 | How much real text may Phase 12b's fixtures from MM3/CL/OCC/YTPL2 keep (the PHX repo is public)? | Decided 2026-10-31 10:21 CDT: Only Timeline bullets and Phase Log headings, real timestamps kept; phase names, commit hashes and all free text replaced by generic placeholders; the deny-list test covers `tests/fixtures/timeline/` (ADR-0026) (phx preflight) | Phase 12b |
| 15 | Do Phases 12b or 12c offer the `v0.2.0` tag (ADR-0023)? | Decided 2026-10-31 10:21 CDT: No. Neither phase asks about a tag or GitHub Release; that stays a separate decision for Nick outside this plan (ADR-0026) (phx preflight) | Phase 12b, 12c |
| 16 | MM3's `main` has untracked files (`runServer.sh`, `serverCheck.sh`, `serverTest.sh`): does Phase 12c count it as idle? | Decided 2026-10-31 10:21 CDT: Yes. Untracked files alone don't make a repo busy; retrofit MM3, stage only the recipe's explicit paths, and never touch, add or delete those files (ADR-0026) (phx preflight) | Phase 12c |
| 17 | Phase 12b preview approval (task 8, ADR-0026): do the timeline previews look right? Light PNGs `/home/nick/.cache/phx-12b-preview/PHX-light.png`, `MM3-light.png`, `CL-light.png`, `OCC-light.png`, `YTPL2-light.png`; dark `*-dark.png` (and `PHX-dark-chromium.png`, the real browser dark mode); the PHX Mermaid block and table `/home/nick/.cache/phx-12b-preview/PHX-block.md`. Answer "approved", or list changes (applied on resume without another stop unless you say "show me again") | Answered 2026-10-31 11:17 CDT: approved | Phase 12b |

## Phase Log
Newest entries at the bottom. Format: `### YYYY-MM-DD HH:MM TZ: Phase NN: <title> (<status>)` (timestamp from `date '+%Y-%m-%d %H:%M %Z'`, never a bare date). **The first bullet is always the Timeline:** `- **Timeline:** started <TS> (claim commit <hash>) · finished <TS> · merged <TS | not merged yet>` (add ` · blocked <TS> to <TS>` per `⛔` interval; *started* is the claim commit's time). Then bullets: built, deviations, follow-ups, tests.

### 2026-10-26 08:35 CDT: Phase 00: Planning & spec refinement (✅ Complete)
- **Timeline:** started 2026-10-26 08:27 CDT · finished 2026-10-26 08:35 CDT
- Source: Nick's request and four follow-up answers in the Claude Code session "Design Phased Project Hypervisor" (recorded verbatim in spec §1).
- Environment checked: Claude Code 2.1.310 (headless flags present: `-p`, `--model`, `--effort`, `--permission-mode` incl. `bypassPermissions`, `--session-id`, `--resume`, `--output-format stream-json`, `--max-budget-usd`), Python 3.14.8, uv 0.13.0, gh 2.103.2 logged in as `antonizick`; `ai-provider` script, its config (PRO_MODEL=sonnet, OpenRouter alias mapping) and the `claude()` bash wrapper.
- Findings that shaped the plan: `ANTHROPIC_MODEL`/`PRO_MODEL` would silently override phase models (R2); the `claude()` wrapper is a bash function unavailable to non-interactive launchers (R7); `/phase` has four interactive points (R3).
- Decisions: ADR-0001 to ADR-0008 accepted; ADR-0009 (limit detection) and ADR-0010 (stdlib runtime) proposed.
- Open: owner question 2.
- 2026-10-26 08:44 CDT: first commit made without asking; the standing git authority was applied to the global CLAUDE.md, the skill templates and the playbook now (ahead of Phase 03, per Nick).
- 2026-10-26 08:41 CDT: Nick answered owner question 1 (MIT) and set PHX as additive and opt-in (ADR-0011, spec A10, R15).

### 2026-10-26 08:51 CDT: Phase 01: Repository foundation & governance (✅ Complete)
- **Timeline:** started 2026-10-26 08:50 CDT (claim commit 792294d) · finished 2026-10-26 08:51 CDT · merged 2026-10-26 08:51 CDT
- Built: LICENSE (MIT), NOTICE, THIRD_PARTY_NOTICES, README, SECURITY (S1–S5), CONTRIBUTING, CODE_OF_CONDUCT (Contributor Covenant 2.1 by reference), CHANGELOG, .gitignore, .editorconfig, `.github/` (bug and feature issue templates, PR template, Dependabot for github-actions and uv, placeholder CI), `docs/PHX_ARCHITECTURE.md` skeleton. Private repo `antonizick/PhaseHypervisor` created (visibility checked) and `main` pushed.
- Deviations: the prompt's copyright holder "Nick Antoncic" is a misspelling; the licence and notices use "Nick Antonizick" (the owner's name per git config and email). Owner question 1 was already decided (MIT), so no default was needed. No ADR needed.
- Follow-ups: Phase 02 replaces the placeholder CI and fills THIRD_PARTY_NOTICES with dev tools; prompt 01 should have its copyright spelling fixed (left as is, historical).
- Tests: none in scope. Every Markdown link in the new files resolves (scripted check); `gh repo view antonizick/PhaseHypervisor --json visibility` is checked at close-out.

### 2026-10-26 08:57 CDT: Phase 02: Python scaffold, CLI skeleton & CI (✅ Complete)
- **Timeline:** started 2026-10-26 08:53 CDT (claim commit 462d097) · finished 2026-10-26 08:57 CDT · merged 2026-10-26 08:57 CDT
- Built: `pyproject.toml` (uv, hatchling, no runtime deps, dev group pytest/ruff/mypy/pre-commit), `uv.lock`, `src/phx/` (`cli.py`, `__main__.py`, `paths.py`, `logging.py`, `redact.py`), `phx` console script and `python -m phx`; argparse subcommands `preflight run resume status stop log answer plan` as stubs (exit 2); `.phx/config.toml` loader with typed defaults; redacting fsync'd JSONL logger with stderr mirror; real CI (ruff, ruff format, mypy strict, pytest on 3.12 and 3.14); `.pre-commit-config.yaml` (ruff, detect-secrets 1.5.0 with `.secrets.baseline`); ADR-0010 Accepted; README dev setup, ARCHITECTURE, THIRD_PARTY_NOTICES, CHANGELOG.
- Deviations: secret scan is detect-secrets (Apache-2.0, pure Python) rather than gitleaks, which needs a Go toolchain on the host. Its baseline records three fake token fixtures in `tests/test_redact.py`. CI is triggered by `pull_request` and pushes to `main`, so the branch was verified through PR #2 before merging.
- Follow-ups: none out of scope. Later phases add modules to `docs/PHX_ARCHITECTURE.md` as built.
- Tests: 35 passed; ruff check, ruff format --check, mypy --strict src and pre-commit clean; CI green on 3.12 and 3.14 (PR #2); `python3 -m phx --version` verified from `src/` with the host Python 3.14.8 and no uv.

### 2026-10-26 09:06 CDT: Phase 03: Hands-off `/phase` contract & standing rules (✅ Complete)
- **Timeline:** started 2026-10-26 08:58 CDT (claim commit a7d072b) · finished 2026-10-26 09:06 CDT · merged 2026-10-26 09:06 CDT
- Built: `docs/PHX_AUTO_MODE_CONTRACT.md`, contract version 1 (trigger, the interactive points and their replacements, refusals, block-with-question and resume, risk rule, `PHX-RESULT` grammar, Gate rules, lock paths and the manual-run check, git authority text, versioning, manual check procedure); ADR-0012; spec amendment R16. Skill (`~/.claude/skills/phased-project/`, backup `~/.claude/backups/phased-project.bak.20261026-0901-phx03/`): `SKILL.md` "Hands-off runs (PHX)" section, Gate rules and Verify check; templates `phase-command` (`PHX-CONTRACT: 1`, step 0, hands-off section), `_shared-instructions` (§1b, pointers), `CLAUDE` (Risk rule section), `IMPLEMENTATION_PLAN` (Gate column and legend, optional `phx` note), `phase-prompt` (Gate in header), `phase-add-command` (Gate cell). Playbook note: new §0 D saying plainly that PHX is optional and manual `/phase` stays the standard, plus Gate and changelog lines. This repo: `.claude/commands/phase.md` and `phase-add.md` regenerated from the templates, shared instructions §1b and pointers, `CLAUDE.md` risk rule wording; README, architecture and CHANGELOG updated.
- ADR-0011 check: template with the hands-off text removed vs the previous template (backup) differs only by step 0, the PHX-running check; steps 1–7 are byte-identical. The ADR-0004 git wording needed no change in `phase-command.md` (it lives in `CLAUDE.md` and the shared instructions, already updated at 08:44 and verified).
- Deviations (ADR-0012): a third result status `refused` for "say so and stop" preconditions, so the verifier never mistakes them for a block; extra required key `contract`; `/phase status` with a running supervisor shows the notice and still prints the table instead of stopping; the lock check uses `flock` rather than a PID. The prompt's ADR-0004 tasks were already done during planning (verified, not redone).
- Fixes found on the way: this repo's `phase-add.md` still said "Never push" (now regenerated); the `phase-add` template pointed to "spec §15" (an MM3 leftover), now "the Amendments section"; playbook §4 still said agents ask before merging and never push (corrected).
- Later prompts updated: 04 (open-question rule, contract marker), 05 (result-line parsing, `refused`), 06 (`refused` row, repair trigger), 07 (exact lock spec, `phx answer` cell format), 09 (what to copy from the templates).
- Follow-ups: the manual check (contract "Manual check") spends tokens and is left for Phase 10. `/phase-add` has no PHX-running check (ADR-0011 keeps it unchanged); revisit in Phase 09 if a `phx` run and `/phase-add` ever collide.
- Tests: no Python changed; 35 passed, ruff, ruff format, mypy strict and pre-commit (detect-secrets) clean. Grep checks: `PHX-CONTRACT: 1` in the template and this repo's `phase.md`; no "Never push" in templates, `SKILL.md` or this repo's rules (only historical mentions in ADR-0004 and prompt 09); no unfilled `{` in this repo outside literal text; every template renders with dummy values. The lock check was exercised with a temporary `XDG_RUNTIME_DIR`: no file and a stale file report nothing, a held `flock` reports `PHX-RUNNING` with the JSON body, and `printenv PHX_AUTO` reports the flag.

### 2026-10-26 09:24 CDT: Phase 04: Plan parser & eligibility engine (✅ Complete)
- **Timeline:** started 2026-10-26 09:09 CDT (claim commit ee4491c) · finished 2026-10-26 09:24 CDT · merged 2026-10-26 09:24 CDT
- Built: `src/phx/plan.py`, read-only and from `main` only (`git show main:…`): `locate_plan` (prefixed, legacy `IMPLEMENTATION_PLAN.md`, `CLAUDE.md` prefix when several), `parse_phase_table` by header name (extra columns, `none`/`n/a`/`—`, comma lists, escaped pipes), `parse_phase_id`/`phase_sort_key` (`15` < `15a` < `16`), `parse_status` (icon or word; zero/two icons and icon/word disagreement flagged), `model_alias` (`UnknownModel`), Gate (column → prompt header → publishing inference → `auto`), `parse_questions` (contract §3, also MM3's legacy "Open questions"/"Proposed default" table and `Q1` IDs, bare `08` and `Phase 15a (Task 6)` needed-by cells), `parse_contract` + `Plan.check_contract()`, test command (`.phx/config.toml` on `main`, else the shared instructions' first clause), `load_live` (`phase-*` branches, worktrees with last commit time and uncommitted count), `detect_drift`, `next_eligible` (next, resume candidates, a reason for every other phase). `phx plan [<repo>] [--json]`. `paths.parse_config` split out of `load_config`. Fixtures `tests/fixtures/plans/{mm3,cl,occ,ytpl2}` (copied from `main`, secret-checked; detect-secrets baseline records three "password" prose false positives in CL's plan) and a synthetic `sample/`; `tests/conftest.py` `make_repo` builds throwaway git repos with an isolated git config. Docs: architecture plan model, `docs/PHX_USER_GUIDE.md` stub, README, SECURITY S3, CHANGELOG, THIRD_PARTY_NOTICES (`coverage`).
- Acceptance: `phx plan` on the four real repos, checked by hand against `/phase status` logic, without touching them (HEAD and dirty counts unchanged; MM3's 3 pre-existing uncommitted files untouched): MM3 next 16 (Q3/Q5 Deferred, not open; 16 inferred `review`), CL none (all ✅), OCC next 11 (12 waits on 11; #9 open for 12; 12 inferred `review`), YTPL2 next 03 (#5, #6, #14 open for 04; #12 for 13; 13 inferred `review`); all four "repo not yet migrated". PHX itself: 04 resume candidate, next 05, contract 1. Branch coverage: 100 % of `plan.py` (and `cli.py`), statements and branches.
- Deviations (ADR-0013): Gate is reported but not part of `next_eligible` (the supervisor applies it); `⛔ Blocked` rows are exempt from the "branch without claim" drift that `/phase status` describes, because block-with-question keeps the branch; the test command is the first clause of the shared-instructions line (CL yields only its planning-repo `shellcheck`, MM3 none); publishing inference is a regex that hits every real release prompt (only extra hit: PHX 04's own prompt, which has a Gate). Added dev dependency `coverage` for the coverage criterion. Hard errors vs soft `Plan.problems` split documented in the ADR.
- Later prompts updated: 06 (use `load_plan`/`load_live`/`detect_drift`, running test commands that need a shell, CL-style skip), 07 (`check_contract`/`require_alias` before launch, Gate after `next_eligible`, sample fixture), 09 (`phx plan` before/after; CL `test_command` question), 10 (sample fixture has a stub `phase.md`).
- Follow-ups: CL may need a `.phx/config.toml` `test_command` if it is ever run hands-off (raised in prompt 09). `paths.py` line 66 (bool-typed config value rejection for a non-bool field) has no test; out of scope.
- Tests: 143 passed (108 new), ruff, ruff format, mypy strict and pre-commit (detect-secrets) clean; also passed on Python 3.12 locally; CI green on 3.12 and 3.14 (PR #3).

### 2026-10-26 10:23 CDT: Phase 05: Session runner & exit classifier (✅ Complete)
- **Timeline:** started 2026-10-26 09:27 CDT (claim commit 7ecc3a4) · finished 2026-10-26 10:23 CDT · merged 2026-10-26 10:23 CDT
- Built: `src/phx/runner.py`: `find_launcher` (ai-provider on PATH → `~/.local/bin` of the env's `HOME` → `claude` with a logged warning), `build_argv` (`-p … --model <alias> --permission-mode bypassPermissions --output-format stream-json --verbose --session-id <uuid>` or `--resume <id>`, optional `--max-turns`, `--max-budget-usd` only on OpenRouter with a configured cap), `build_env` (`PHX_AUTO=1`, no `ANTHROPIC_MODEL`), `provider_snapshot` (`ai-provider get`; on OpenRouter an allowlist parse of `ai-provider env`, key never kept or logged), `run_session` (own process group, redacted transcript `sessions/<phase>-<n>.jsonl`, per-event callback for heartbeats, idle/wall timeouts with SIGTERM→SIGKILL, `Usage` from the `result` event, `launch`/`timeout`/`session_end` in `run.jsonl`), `probe()` (1-turn `haiku`, state dir, no `PHX_AUTO`). `src/phx/classify.py`: `parse_result_line` (contract §6), `parse_reset` (`7:40pm`, `10pm`, `Oct 28, 9am`, `Jan 2, 2027, 9am`, `in 2h 15m`, IANA zone → local), `epoch_to_local`, `classify`. Config keys `idle_timeout_s`, `wall_timeout_s`. Fakes `tests/fakes/claude` and `tests/fakes/ai-provider`; 16 stream fixtures with a provenance README.
- ADR-0009 verified and **Accepted**: real stream shape captured (dead port; local fake API answering 429), real limit text from transcripts (`You've hit your session limit · resets 7:40pm (America/Chicago)`, `error: rate_limit`, 429), message templates and the `rate_limit_event` builder read from the 2.1.310 binary, and a real `rate_limit_event` (`resetsAt` epoch seconds) seen in the live probe. `--verbose` is required with `-p` + stream-json (exit 1 otherwise). Docs and web have no official description; issue reports quote the same text.
- Deviations (ADR-0014, spec R17): a ninth class `no_result` (clean end without a valid result line; verification decides) instead of forcing `complete`/`crash`; a 429 on OpenRouter is `provider_error(rate_limited)`, not a Pro limit; `provider_error` kinds `credits`, `rate_limited`, `server`, `budget`, `invalid_request`, `unknown`.
- Real call (optional, allowed by the prompt): one `haiku` probe through the real `ai-provider` on Anthropic Pro: `complete`, exit 0, 24,371 tokens (mostly cached system prompt), $0.0032 notional, 6.1 s. Its sanitised stream is fixture `probe_real.jsonl`.
- Bug found by the tests and fixed before commit: the launcher looked up `~/.local/bin/ai-provider` under the real home instead of the child env's `HOME`, so one test reached the real `ai-provider` script (which then exec'd the fake `claude` first on PATH; no tokens, no key read since `HOME` was a temp dir).
- Docs: architecture (runner/classifier section, class table, fakes), spec R17, SECURITY S2 (transcript redaction, `ai-provider env` allowlist), user guide (`.phx/config.toml` keys), CHANGELOG. Later prompts: 06 (`no_result` row, outcome fields, how to use the fakes), 10 (how to simulate a limit with the fake; no config key).
- Follow-ups: the probe loads the global `CLAUDE.md` and system prompt (~24k mostly cached tokens); Phase 10 can measure `--safe-mode` for probes. Weekly-limit text and a `rejected` `rate_limit_event` are documented rather than captured live; record one if a real limit occurs (Phase 10).
- 2026-10-26 10:25 CDT: CI on `main` failed after the merge: two classifier tests assumed the local zone was America/Chicago (CI runs in UTC; the code correctly returns local time). Fixed on `main` by pinning `TZ` in `tests/test_classify.py`; suite now passes under UTC, Asia/Tokyo and America/Chicago.
- Tests: 234 passed (91 new), ruff check, ruff format --check, mypy --strict src and pre-commit (detect-secrets) clean; coverage 98 % overall, 100 % on `classify.py`, 96 % on `runner.py`.

### 2026-10-26 15:37 CDT: Phase 06: Verifier & recovery (✅ Complete)
- **Timeline:** started 2026-10-26 15:16 CDT (claim commit 81e5199) · finished 2026-10-26 15:37 CDT · merged 2026-10-26 15:37 CDT
- Built: `src/phx/verify.py`: `verify_phase(repo, NN, classification, baseline=…)` → `Verdict` with pass/fail/skip checks and evidence (status; `branch_merged`, `branch_deleted`, `worktree_removed`, `phase_log` with Timeline, optional `pushed` for ✅; `question_recorded`, `phase_log` with a blocked interval, optional `branch_kept` for ⛔; optional `work_in_progress` for 🔄; optional `main_unchanged` for `refused`; always `main_checkout` and `main_clean` against a pre-launch `Baseline`), the test command run on a temporary `git clone` of `main`'s commit through a shell-free interpreter (`parse_command`/`run_command`: `&&`, `cd`, `NAME=value`, quotes, `**` globs; config key `test_timeout_s`), and the result line reconciled with the repo (`needs_review` on any disagreement). `src/phx/recover.py`: `decide` (the decision table, 14 rules, each logged by name), `repair_blocked` (the only write: ⛔ Status cell, plan file only, `chore(plan): phase NN blocked (recorded by phx)`, push if `origin`), `find_claude_processes`/`live_sessions`/`check_resumable` (`/proc` scan of the phase worktree and the main checkout, own ancestors excluded), `handle_outcome` (repair → verify → live check → decide → triage → `decision` event). `src/phx/triage.py`: one tool-less `haiku` turn (`--tools ""`, `--permission-mode default`, `--max-turns 1`, state dir), ≤ 150 words, redacted, cost logged, never raises. `plan.set_status_cell`; `runner.build_argv`/`run_session` gain `permission_mode` and `extra_args`. Tests: `tests/scenarios.py` builds repos in every state a session can leave; `test_verify.py`, `test_recover.py` (every decision-table row end to end with the Phase 05 fakes, asserting action and logged reason), `test_triage.py`; fixture `tests/fixtures/streams/triage.jsonl`.
- Acceptance: every decision-table row has a test asserting both `Decision.action`/`rule` and the `decision` event's `action`/`rule`/`reason` in `run.jsonl`; `test_verification_never_touches_main_checkout` and `test_complete_verified` compare HEAD, `git status`, worktree list, branches and the plan file before and after (the only write is the tested ⛔ repair). Real repo, read-only: `verify_phase` on PHX phase 05 → complete and verified, the four `uv run` checks passing in a clean clone (12.2 s for pytest), main checkout unchanged, no temp clone left; phase 06 → in progress.
- Deviations (ADR-0015, spec R18): the live-session check also covers the **main checkout**, because Claude Code's process keeps the directory it started in (observed: this session's `claude`, pid 9892, has the main checkout as cwd), so a worktree-only check (spec R15 text) would miss every real `/phase` session. A ✅ and verified phase goes to the next phase whatever the session's class. `no_result` on an unclaimed phase pauses. CL-style commands naming paths the repo lacks are `skip` only when they come from the shared instructions. Pre-existing uncommitted files (baseline) do not fail `main_clean`.
- Later prompts updated: 07 (how to call `capture_baseline`, `handle_outcome`, act on each `Decision.action`, count recoveries, `check_resumable` for R14, early `parse_command` check), 11 (threat model covers the interpreter and the triage prompt; `recover.py` coverage gap named).
- Follow-ups: `recover.py` is at 95 % (commit-failure and push-timeout paths of `repair_blocked`, some `/proc` read errors untested); Phase 11 targets 100 %. Triage still loads the global `CLAUDE.md` (as the probe does); Phase 10 can measure `--safe-mode` for both. A Claude session open in the main checkout for unrelated work makes a resume pause ("may be running phase NN"); Phase 10 will show whether that is too cautious in practice.
- Tests: 336 passed (102 new), ruff check, ruff format --check, mypy --strict src and pre-commit (detect-secrets) clean; coverage 98 % overall (verify 99 %, triage 99 %, recover 95 %).

### 2026-10-26 16:33 CDT: Phase 07: Supervisor loop, state & notifications (✅ Complete)
- **Timeline:** started 2026-10-26 16:08 CDT (claim commit 38ca68a) · finished 2026-10-26 16:33 CDT · merged 2026-10-26 16:33 CDT
- Built: `src/phx/supervisor.py`: `Supervisor.run()` takes both locks, refuses a paused repo unless `phx resume`, carries sessions/wait/recoveries over from `state.json`, then loops: plan from `main` + contract check (first round: config from `main`, `parse_command` warnings, launcher) → `_select` (pending wait → `🔄` via `check_resumable` and the recorded session or a fresh `/phase --auto` → `⛔` pause-or-resume → `next_eligible` → finished / "nothing eligible" pause) → Gate owner/review, `--pause-after`, `--until`, `--max-phases` → `capture_baseline` → `run_session(cancel, on_start)` → `handle_outcome` → act on `Decision.action` (recoveries counted in `state.json`, a limit resume not counted). Suspend-safe usage-limit waits (wall-clock wake, 60 s steps, `ai-provider get` every `poll_interval_s`, switch to OpenRouter resumes at once, `haiku` probe at wake, back-off 30 min…6 h, re-probe every `limit_poll_interval_s` after a known reset). Graceful stop on SIGTERM/SIGINT/SIGHUP. Dry run simulates without lock, state or launch. Exit codes 0/1/3/4. Catch-all logs `supervisor_error`. `locks.py` (contract §8 exactly; the test runs the contract's shell check verbatim from the doc against a lock held by `locks.py`), `state.py` (atomic, 0600), `notify.py` (silent `notify-send`, degrades when no display/bus/binary), `vault.py` (Log line + `updated:` only), `detach.py` (`systemd-run --user --unit phx-<repo> --collect`, `KillMode=mixed`, env allowlist). CLI: `run`/`resume` (`--detach`, `--pause-after`, `--until`, `--max-phases`, `--dry-run`), `status [<repo>] [--json]`, `stop [--timeout]`, `log [-f] [--json] [-n]`, `answer <repo> <#> "<answer>" [--force]`. `run_session` gains `cancel`/`on_start`, `classify` a `stopped` timeout kind, `plan.set_question_status`. Test doubles: `tests/fakes/fake_agent.py` (the fake `claude` as a scripted agent that claims, merges, blocks or hits a limit for real), `tests/fakes/notify-send`, `PHX_FAKE_PROVIDER_FILE` in the fake `ai-provider`.
- Acceptance: `tests/test_supervisor.py` runs the 3-phase sample plan end to end with the fakes: unattended happy path (3 phases, models haiku/haiku/sonnet, notifications, totals, vault line); block → `phx answer` → resume; open question holding the next phase; usage limit with reset time (fake clock, ≥ 3600 s waited, 12+ provider checks, same session resumed); without reset time (30 then 60 min back-off, second probe); provider toggled mid-wait (no probe, resumed within 1000 s); auth error at the probe; wait surviving a stop; session crash → `--resume`; ladder exhausted; supervisor crash → recorded session resumed; `🔄` without a session → fresh; live session → pause; `--pause-after`; `--max-phases`/`--until`; review and owner Gates; machine-wide and per-repo lock contention; `phx stop` mid-phase in-process and against a real `python -m phx run` process (exit 4, phase `🔄`, session resumed next run); `--dry-run` spends nothing (no call, no state, no session file); refusals (outside the work root, unmigrated repo, `refused` session). Each test asserts the `run.jsonl` events (`select` rule, `decision` rules, `wait_*`, `provider_switch`, `run_end` rule and reason). **Manual `--detach` check (2026-10-26 16:33 CDT):** on a throwaway sample repo with the fakes, `phx run --detach` launched from a `setsid` shell that exited at once; unit `phx-PhxDetachCheck` stayed active with its session running; `phx status` showed PID and unit; `phx stop` stopped it in ~1 s (phase left `🔄`, session recorded); `phx resume --detach` resumed that session (`select` rule `resume_recorded`), completed 01 and 01a, paused at 01a's review Gate; the unit was collected. OSMods updated.
- Install (task 9, ADR-0016): `uv tool install --editable /home/nick/Work/PhaseHypervisor` → `~/.local/bin/phx` (`phx 0.0.0`); OSMods write-up `PhaseHypervisor (phx).md` and the index updated. Linger checked: `no`, left unchanged and documented.
- Deviations: a pause is sticky until `phx resume` (`phx run` refuses with the reason); `phx resume` also runs. S1 is enforced as "under `$PHX_WORK_ROOT`, default `~/Work`, not root" (env override for tests and pilots). `limit_poll_interval_s` is the re-probe interval after a known reset time passed (the spec's back-off covers "no reset time"). Extra module `state.py` and `detach.py`. The OSMods index is `OSMODs README.md` (the global instructions say `README.md`; updated the real file).
- Later prompts updated: 08 (where the preflight staleness check goes), 10 (`--detach` does not pass `PHX_FAKE_*`; use foreground or shims), 11 (threat-model the S1 override, the detach allowlist, stale lock files, `phx answer`).
- Follow-ups: coverage of `cli.py` (72 %, the stop/detach paths run in subprocesses) and `detach.detach` (manual check only) for Phase 11; `phx status` shows the provider only after the first session of a run ends; probe and triage costs are logged in their own events but not added to the run's totals; a detached run stops at full logout while linger is `no` (Nick's call).
- Tests: 375 passed (39 more than Phase 06), ruff check, ruff format --check, mypy --strict src and pre-commit (detect-secrets) clean; coverage 92 % overall (supervisor 89 %, locks 94 %, state 97 %, notify 97 %, vault 92 %).

### 2026-10-26 17:01 CDT: Phase 08: Preflight question sweep (✅ Complete)
- **Timeline:** started 2026-10-26 16:43 CDT (claim commit 6fa55bb) · finished 2026-10-26 17:01 CDT · merged 2026-10-26 17:01 CDT
- Built: `prompts/PHX_preflight.md` (the session prompt: read only the plan, `CLAUDE.md`, spec Amendments, ADR index and remaining prompts; list (a)–(h) decision items per phase; cheap prerequisite checks, key files checked for existence only; AskUserQuestion rounds of ≤ 4, recommended first, `(Recommended)`, Option | Pros | Cons for trade-offs; answers as `Decided <TS>: … (phx preflight)` plus ADRs; Gate proposals confirmed with Nick, Gate column added if missing; commit `docs(plan): phx preflight <TS>`; run the record command; Obsidian log line; publishing never pre-approved). `src/phx/preflight.py`: `check_can_start` (refuses on a held supervisor lock, off-`main` checkout, any `🔄` phase with a pointer to `phx status`, or nothing left), `scan_leads` (paragraph-joined sentences tagged publishing/ask/credential/spend/manual/risk, ranked, clipped around the match), `suggest_gate`, `relevant_questions` (open, plus deferred ones a remaining phase needs), `gather_facts`, `assemble_prompt`, `prepare`/`launch` (interactive `ai-provider run --model opus --session-id … --name … --append-system-prompt-file <prompt> "<kickoff>"`, no `PHX_AUTO`/`ANTHROPIC_MODEL`, prompt saved 0600 in the state dir), `record` (`.phx/preflight.json` from `main`, commits only that file, pushes), `check_freshness`. CLI `phx preflight [<repo>] [--dry-run | --check | --record [--unresolved …] [--session-id …]]`; `phx run/resume --require-preflight`; `phx status` shows the preflight line. Supervisor: `_check_preflight` in the first round next to `_check_test_commands` (warning or `run_end` with rule `preflight_missing`/`preflight_stale`/`preflight_invalid`), also in `--dry-run`. Wheel force-includes the prompt as `phx/PHX_preflight.md` (verified by installing a built wheel in a scratch venv). The fake `claude` gains an interactive mode (`PHX_FAKE_EXPECT`, `PHX_FAKE_PREFLIGHT_RECORD`, `PHX_FAKE_PROMPT_COPY`).
- **Task 2 check (interactive start):** `--append-system-prompt-file` is accepted without `-p` on Claude Code 2.1.310, verified with no tokens (dead `ANTHROPIC_BASE_URL`): a missing file fails with "Append system prompt file not found" before any UI or API call, an unknown flag with "unknown option"; the binary's option text has no "only works with --print" note.
- Acceptance: (1) MM3: `test_mm3_acceptance_publication_caught` builds the preflight prompt for the MM3 fixture: phase 16 is the only remaining phase, its row suggests `review (publishing)`, the deferred Q3 (GitHub owner, name, visibility) and Q5 are listed, the top leads include `[publishing, ask] line 39: «**Only after he explicitly confirms** … gh repo create …»`, the GHCR/GPL "decide with Nick" and the Firefox click-through, and the instructions turn publishing into a confirmed `review` Gate with no pre-approval. The same dry run on the **real** MM3 repo (read-only; HEAD and dirty count unchanged) gives the same rows and lead. (2) No real preflight was run (Phase 10). This repo's own dry run is refused correctly while 08 is `🔄`.
- Deviations (ADR-0017, spec R20): PHX builds the context itself (phases, suggested Gates, questions, leads, facts) so the session reads less; the record is written by `phx preflight --record`, not by the agent, so the fingerprint is PHX's; "plan changed" means a row definition changed (status and inferred Gates excluded) or an unseen open question appeared, otherwise every completed phase would make it stale; the session runs with Nick's own permissions, not bypassed; `phx preflight` skips the S1 work-root check (no bypass, Nick present) but refuses root; `--require-preflight` ends the run `failed` (exit 1), not a sticky pause. The dead "not implemented yet" fallback in `cli.main` and its stub test are removed, since every subcommand now exists.
- Later prompts updated: 09 (`/phx preflight` cannot host an interactive session: use `--check`/`--dry-run` and tell Nick to run it in a terminal; adding the Gate column changes fingerprints, so preflight after migrating), 10 (how to run, check and measure the real preflight; `--require-preflight`), 11 (threat model: quoted repo text in the preflight prompt, the `--record` write path).
- Follow-ups: `cli.py` coverage stays at 73 % (the real interactive launch path needs a TTY; Phase 10 exercises it for real; Phase 11 target). The preflight session's tokens are not in `run.jsonl` (no stream capture for an interactive session); Phase 10 measures them from Claude Code's session record. Lead patterns are heuristics tuned on MM3 and the sample plan; Phase 10 may tune them after the first real preflight.
- Tests: 419 passed (45 new: 41 in `tests/test_preflight.py`, 4 in `tests/test_supervisor.py`; one stub test removed), ruff check, ruff format --check, mypy --strict src and pre-commit (detect-secrets) clean; `preflight.py` coverage 97 %.

### 2026-10-26 17:17 CDT: Phase 09: Roll out to existing projects (✅ Complete)
- **Timeline:** started 2026-10-26 17:08 CDT (claim commit 661c1bf) · finished 2026-10-26 17:17 CDT · merged 2026-10-26 17:17 CDT
- **Built:** the hands-off contract in all four existing phased projects, one `chore(phx): adopt hands-off phase contract` commit each on `main` (explicit paths only): MeetingMaster3 `ba51654`, chessloopDeploy `dec549e`, OCC `2e0a7d4`, YTPL2 `2935948`; plus `chore(phx): /phase-add may push main (ADR-0004)` in MM3 `fd0f737`, OCC `900d543`, YTPL2 `60132bb`. Per repo: `phase.md` (marker, step 0, hands-off section, `[--auto]` hint), shared instructions (pointers, block-with-question section, ADR-0004 merge wording, `PHX-RESULT` note), `CLAUDE.md` (Risk rule, ADR-0004 git rule), plan (Gate column `auto`, `review` on the release phase, legend, `phx` paragraph), an ADR with its index row and a vault log line. `phx plan` before and after: same next phase (MM3 16, CL none, OCC 11, YTPL2 03), no new problems, `Contract: 1`. `~/.claude/commands/phx.md` (`/phx status|run|preflight [repo]`; `preflight` uses `--check`/`--dry-run` only, `run` confirms before `--detach`), user guide sections, README, CHANGELOG, ADR-0018. Skill `SKILL.md` and the playbook note gained "Migrating to the hands-off contract" (backups in `~/.claude/skills/phased-project/.backup/`). OSMods note and README updated. Plan fixtures refreshed from the migrated repos.
- **Acceptance:** every idle repo migrated and committed (all four were idle; none pushed because none has a remote); no skipped repo; interactive `/phase` unchanged (diff read: only step 0, the inert hands-off section, the ADR-0004 wording and the Gate column differ); `grep -ri "never push"` in the four repos' `CLAUDE.md` and shared instructions finds only CL's deliberate "planning repo local only".
- **Deviations / flags for Nick:** (1) **CL keeps stricter rules by design**: planning repo stays local-only, product PRs stay under ADR-0012; its block-with-question section is **§1c** because §1b is already its product-changes section. (2) The older "Ask Nick whether to merge" (CL, YTPL2) and "Never push…" (MM3, OCC, YTPL2) were replaced by the ADR-0004 text, since they predate your 2026-10-26 08:44 CDT standing instruction. (3) MM3's main checkout has three unrelated untracked scripts (`runServer.sh`, `serverCheck.sh`, `serverTest.sh`), left alone. (4) MM3's "Open questions" table is named so in its §1b ("Open questions row"). (5) The closing "remove temporary files or processes" wording in MM3's merge item was dropped when its close-out line was replaced.
- **Follow-ups:** decide whether CL needs a `.phx/config.toml` `test_command` (its plan yields only `shellcheck lab/**/*.sh`; CL is complete, so low priority). Run `phx preflight` per repo before the first real run (every Gate is now explicit, so any earlier record is stale); Phase 10 does this for the chosen pilot. The `/phx run` command was written but not exercised in a live session (no tokens spent here).
- **Tests:** 419 passed (no new test count: 7 existing tests moved to the migrated state, and `test_prepare_notes_unmigrated_repo` now removes the marker itself), ruff check, ruff format --check and mypy --strict src clean.

### 2026-10-26 22:22 CDT: Phase 10: Pilot runs & tuning (✅ Complete)
- **Timeline:** started 2026-10-26 17:35 CDT (claim commit 040388b) · finished 2026-10-26 22:22 CDT · merged 2026-10-26 22:22 CDT
- **Built:** real-token pilots and `docs/PHX_PILOT_REPORT.md` (measured per-session tokens, cache, cost, wall time, waits). Dry runs on MM3, CL, OCC and YTPL2. Throwaway plan `~/Work/tries/phx-pilot` (`PXP`, 9 haiku/sonnet phases, no remote; vault note kept outside the real vault) through a real preflight, hands-off phases, an agent-raised block → `phx answer` → `phx resume`, a usage limit on a real session (a `PATH` shim that ends the real `ai-provider run` and prints the fixture's limit lines: 308.6 s wait, 1 probe, same session resumed), `phx stop` → `phx resume` of the same session, and a manual → PHX → manual handover. Real plan (Q2): YTPL2 Phase 03 on opus, `--max-phases 1 --require-preflight --detach`: 1,141 s, 10.77 M tokens, $6.12, merged `a3f9bfe`; paused `verification_failed` because the clean clone had no `node_modules`, verified after YTPL2 `546f4b3` (tracked `.phx/config.toml` test command with `npm ci` first). Fixes with regression tests (`a936c20`, `3dd1689`): the R14 live-session guard ignores idle main-checkout sessions and `bg-pty-host` wrappers (ADR-0019, spec R21); cut-off sessions count their per-message tokens; clearer owner-gate and waiting messages; stale recorded sessions dropped (`session_dropped`); normalised launcher path. `~/.claude/commands/phx.md`: `resume` verb, always `--detach` (backup `~/.claude/commands/.backup/phx.md.20261026-1837`; OSMods updated).
- **Acceptance:** the sample plan completed hands-off with the block (07), the interruption (09, and 05 by Nick) and the limit (08) each exercised and logged; one real phase of a real project (YTPL2 03) completed hands-off and is documented to YTPL2's standard (Phase Log with Timeline and Model bullet, vault note, ADRs, verified by PHX after the config fix); the report gives measured numbers only (the one extrapolation is labelled).
- **Deviations / flags for Nick:** (1) Nick drove PXP phases 01–06 himself, including the handover (04 and 06 by hand, Gate `owner` set in the preflight); I added phases 07–09 for the block, limit and stop. (2) The contract manual check ran inside PXP instead of a separate repo; step 4 was not reached (PHX never launches with an open question), step 6 only partly (manual `/phase` refused on dependencies, and fails open when its lock check is denied), and step 7 was **not run**: the auto-mode classifier refused this session's launch of a bypass-permissions `/phase next --auto`. (3) Real preflights only for PXP and YTPL2 (Nick's choice); MM3, CL and OCC got dry runs only and still have no preflight record. (4) ADR-0009 unchanged: no real Pro limit or provider toggle happened. (5) YTPL2 is left paused (`verification_failed`, already verified by hand); `phx resume /home/nick/Work/YTPL2` would start Phase 05 (04 is Gate `owner`). (6) No preflight cost is recorded (Claude Code writes none for interactive sessions); tokens come from the transcripts.
- **Follow-ups:** Phase 11 task 8: make `/phase` step 0 fail-closed everywhere; threat-model the ADR-0019 heuristic; `phx resume --require-preflight` clears the pause before refusing; test the test command in a clean clone at preflight / dry-run time and tell triage the clone has no installed dependencies. Delete `~/Work/tries/phx-pilot`, `~/Work/tries/phx-pilot-vault` and `~/.local/state/phx/phx-pilot` when the report no longer needs them.
- **Tests:** 428 passed (9 new regression tests in `test_recover.py`, `test_runner.py`, `test_supervisor.py`), ruff check, ruff format --check and mypy --strict src clean.

### 2026-10-26 23:46 CDT: Phase 11: Hardening, security review & QA (✅ Complete)
- **Timeline:** started 2026-10-26 23:03 CDT (claim commit 45f24e0) · finished 2026-10-26 23:46 CDT · merged 2026-10-26 23:46 CDT
- **Built:**
  - **Threat model** `docs/PHX_THREAT_MODEL.md`: 20 threats rated, each with its mitigation and test, or an accepted residual. No High risk is left unmitigated; T1/T2 (bypass permissions, prompt injection) are accepted on record at M.
  - **Manual `/phase` step 0 is fail-closed** (`PHX-CHECK-DONE` sentinel, ADR-0020, contract stays version 1). Applied in PHX, MM3 `81ee0a6`, CL `9555f22`, OCC `a1d5cdd` and YTPL2 `582b460` (one commit each, plus a vault log line each), the skill (`templates/phase-command.md`, `SKILL.md`; backups `~/.claude/skills/phased-project/.backup/*-phase11`) and the playbook.
  - **Redaction:** JSON, escaped-JSON and generic `*TOKEN`/`*API_KEY`/`*SECRET`/`*PASSWORD` assignments; names after an escaped newline; output stays valid JSON; idempotent.
  - **Redaction audit:** `tests/redaction_audit.py`, kept as `tests/test_redaction_audit.py`. The Phase 10 state (26 files, 2,081 lines) and the vault notes PHX wrote are clean.
  - **Full disk:** a full state disk no longer ends a run.
  - **Git lock contention:** failed commits restore the file instead of running `git checkout`, which `index.lock` also blocks (a real bug, found by the new tests).
  - **Vault:** the note path is confined to `$PHX_VAULT_ROOT`.
  - **Preflight record** refuses symlinks.
  - **Data fencing:** triage and preflight data cannot close their fences.
  - **Test commands:** run in their own process group, killed whole on timeout and on `phx stop`.
  - **Phase 10 findings:**
    - F6: a refused `phx resume` keeps its pause.
    - F8: the claim commit counts as phase activity.
    - F9: `phx run --dry-run` runs the test command in a clean clone and suggests a dependency-installing `test_command` (`--skip-test-check`); triage gets the hint when the tests check failed.
  - **Failure-injection suite** `tests/test_failure_injection.py`: `kill -9` mid-phase and mid-state-write, full disk, `index.lock`, push timeout, suspend and a backwards clock, plan edited mid-run.
  - **Coverage tests:** detach/stop/signals via a fake `systemd-run`, which also checks the env allowlist end to end.
  - ADR-0020 and ADR-0021; spec amendment R22.
- **Reviews:**
  - `/security-review` of the full codebase: 2 Medium findings, both fixed in `18649f4`:
    - escaped-newline secrets in transcripts;
    - `preflight --record` writing through a committed symlink.
  - `/code-review high` of `src/phx`: 10 findings, all fixed in `fbce26f`. The three that matter most:
    - the dry-run test check ran before the S1 guard;
    - unquoted secret values were cut short at punctuation;
    - a failed final save could lose a pause.
- **Acceptance:**
  - The threat model is complete, with no unmitigated High risk.
  - All checks pass.
  - No secrets in any PHX output from the pilots: real-state audit via `PHX_AUDIT_DIR=~/.local/state/phx`.
  - Coverage is 95 % overall and 100 % on `plan.py`, `classify.py` and `recover.py` (was 93 % / 99 % / 100 % / 95 %).
  - Real check: `phx run /home/nick/Work/YTPL2 --dry-run` ran YTPL2's configured `npm ci --prefix frontend && make check` in a clean clone: pass, 29 s, repo untouched.
- **Deviations:**
  - F9's test check lives in `--dry-run`, not in the preflight context step, which must stay instant (ADR-0021 §7). `--dry-run` now takes the test time unless `--skip-test-check` is given.
  - A stop that interrupts verification's tests pauses as `stopped_during_verification`, so the outcome is not misreported as a verification failure.
- **Follow-ups closed:**
  - Phase 04: `paths.py` bool test.
  - Phase 06: `recover.py` 100 %.
  - Phase 07: `cli.py` stop, detach and signal paths and `detach.detach` are now tested (`cli.py` 74 → 84 %).
  - Phase 10: all four task 8 items.
  - The `/phase-add` check from Phase 03 is closed with no change: `/phase-add` only commits plan rows, and PHX re-reads the plan every round and respects the new rows (`test_plan_edit_mid_run_*`).
- **Follow-ups deferred (explicitly):**
  - **Probe and triage cost in the run totals** (Phase 07). They are logged in their own events; adding them is accounting, not hardening. Candidate for after v0.1.0.
  - **`phx status` provider before the first session** (Phase 07). Cosmetic.
  - **Linger for detached runs across logout** (Phase 07). Nick's call; the user guide documents it.
  - **`--safe-mode` for probe and triage** (Phases 05/06). Needs a token measurement on real sessions; out of scope for QA.
  - **Lead-pattern tuning** (Phase 08). Needs more real preflights.
  - **CL `test_command`** (Phase 09). CL is complete; only needed if CL is ever run hands-off.
  - **Pilot directories** (Phase 10). Nick decides when to delete `~/Work/tries/phx-pilot`, `~/Work/tries/phx-pilot-vault` and `~/.local/state/phx/phx-pilot`. They are not mine to remove. Note that PHX now needs `PHX_VAULT_ROOT=~/Work/tries/phx-pilot-vault` to write that pilot's vault note.
  - **Prompt 01 copyright spelling** (Phase 01). Historical; stays as is.
  - **Accepted residual risks:** listed in the threat model §3 (T1, T2, T7, T19 at M).
- **Later prompts:** `prompts/PHX_phase-12-release.md` now reads the threat model and starts its known limitations from §3.
- **Tests:** 491 passed, 1 skipped (`PHX_AUDIT_DIR` unset; it passes when set). That is 63 new tests: `test_failure_injection.py` 21, `test_cli_detach.py` 7, `test_redaction_audit.py` 4, plus additions to `test_redact`, `test_recover`, `test_plan`, `test_verify`, `test_triage`, `test_preflight`, `test_supervisor`, `test_supervisor_units` and `test_paths`. ruff check, ruff format --check and mypy --strict src are clean.

### 2026-10-27 04:40 CDT: Phase 12: Release v0.1.0 (✅ Complete)
- **Timeline:** started 2026-10-27 04:34 CDT (claim commit 2d55bfb) · finished 2026-10-27 04:40 CDT · merged 2026-10-27 04:42 CDT
- **Model:** ran as claude-sonnet-5-5 (plan lists Sonnet 5.5)
- **Built:** version `0.1.0` (`pyproject.toml`, `src/phx/__init__.py`, `uv.lock`); CHANGELOG `[0.1.0]` heading; `docs/PHX_FINAL-REPORT.md` (what was built, Definition of done with evidence, measured pilot results, limitations from threat model §3 and the deferred follow-ups, Mermaid gantt and table of the build timeline); README status and doc table; Definition of done boxes ticked. Outside the repo: playbook note "Released command set", OSMods write-up and index, Obsidian project note (status `complete`).
- **Definition of done:** all 11 boxes checked with evidence in the report §2. One honest gap is recorded there: no real Pro usage limit or provider toggle has happened (the limit path ran on a real session through a shim; the toggle is covered by tests).
- **Release:** tag `v0.1.0` pushed to the private `origin` (visibility checked `PRIVATE`). No GitHub Release object was created and the repo was not made public; both need Nick's confirmation (asked in the close-out message).
- **Deviations:** (1) CI runs on pushes to `main`, not on tags, so "CI green on the tag" means the run on the tagged commit. (2) **CI on the tagged commit `c138341` was red**: `tests/test_cli_detach.py::test_detach_stop_and_allowlist` failed on both Python versions (it had failed the same way on the Phase 11 merge-time commit, which I had not noticed). Cause: the detached fake agent got no git identity on the runner (the fake `systemd-run` passes only the env allowlist, correctly), so its claim commit failed; a second race let `phx stop` arrive before the claim commit. Test-only fixes `0d8fcc5`, `53cf43f` (one lint slip, red) and `b8ac129`: **CI is green on `b8ac129`**. Tag `v0.1.0` still points at `c138341`; moving a pushed tag needs Nick's confirmation, so it is left and asked in the close-out message.
- **Follow-ups:** the report's §4 lists L1–L12 (pilot directories to delete, YTPL2 paused, probe/triage cost totals, `--safe-mode`, first real usage limit, preflights for MM3/CL/OCC).
- **Tests:** 491 passed, 1 skipped; ruff check, ruff format --check and mypy --strict src clean; coverage 95 %.
- 2026-10-27 04:59 CDT: at Nick's explicit request, tag `v0.1.0` was moved to the green commit `b8ac129` (forced tag update, was `c138341`) and the repo `antonizick/PhaseHypervisor` was made **public** (secret scan of history first: only a fake test fixture matched). No GitHub Release object created.

### 2026-10-27 05:16 CDT: Planning: phase 12a inserted (Planned)
- **Timeline:** started 2026-10-27 05:11 CDT · finished 2026-10-27 05:16 CDT
- **Request (Nick, via `/phase-add`):** is it possible and practical to package the whole `/phased-project` + `/phase` system (skills, commands, dependencies and instructions on how they work together) in the PHX repo, so other users can deploy it and use PHX? Answer recorded in the prompt: yes. `phx` already falls back to `claude` without `ai-provider` and has a configurable vault root. The gap is the skill, its templates and `/phx`, which carry about 95 personal references and rely on rules in Nick's global `CLAUDE.md`.
- **Scope:** a Claude Code plugin (marketplace in this repo) with a generic `phased-project` skill and `/phx`, plus a manual-copy fallback; optional "Phased-project settings" in the user's `CLAUDE.md` and `examples/CLAUDE.user.md`; `docs/PHX_GETTING_STARTED.md`; portability wording (README, user guide, SECURITY, threat model T19); Nick's install switched to the repo copy with backups and a regression diff; deny-list test; spec amendment R23.
- **Placement:** after 12 (every phase is complete; it builds on the released, now public repo). No not-started phases, so nothing to rewire. Gate `review`: it publishes to a public repo and changes Nick's live skill.
- **Model:** Opus 5.5, because it rewrites the templates every future project is generated from, and the hands-off contract text must survive byte-for-byte.
- **Decisions:** ADR-0022 (repo is the source; plugin plus manual fallback; new public guide, playbook stays private). Left to the phase: plugin namespacing, symlink vs plugin for Nick, settings format. No new owner questions. Tagging `v0.2.0` or a plugin tag and any GitHub Release are asked at close-out (ADR-0004).
- **Grounding notes:** `claude plugin validate|details|tag` exist in Claude Code 2.1.310. `~/.claude/commands/phx.md` hard-codes Nick's project aliases. README still lists `ai-provider` as required.
- **Files:** `prompts/PHX_phase-12a-shareable-method-package.md` (new), this plan (row, graph, model rationale, Last updated), `docs/PHX_DECISIONS.md` (ADR-0022), vault note `02 Projects/PHX Implementation Plan.md`.

### 2026-10-27 05:47 CDT: Phase 12a: Shareable method package (✅ Complete)
- **Timeline:** started 2026-10-27 05:31 CDT (claim commit 76f9f5e) · finished 2026-10-27 05:47 CDT · merged 2026-10-27 05:47 CDT
- **Model:** ran as claude-opus-5-5 (auto mode; plan lists Opus 5.5)
- **Built:**
  - **Plugin:** marketplace `phasehypervisor` (`.claude-plugin/marketplace.json`, owner `antonizick` + URL, no email) with plugin `phased-project` 0.1.0 (`plugins/phased-project/`: `.claude-plugin/plugin.json`, `README.md`, `skills/phased-project/SKILL.md` + 10 templates, `commands/phx.md`). `claude plugin validate` passes on both, also with `--strict`. Only advice: no icon. A real install into a scratch `HOME` (`claude plugin install phased-project --marketplace <worktree>`, no tokens) loaded both components at ~262 always-on tokens.
  - **Generic skill:** "Nick" is now `{{OWNER}}` (capitalised at sentence start). Vault and OS-log text sits in `{{#VAULT}}…{{/VAULT}}` / `{{^VAULT}}…` and `OS_LOG` sections. New markers `{{OS_LOG}}` and `{{METHOD_LINK}}`. Values come from an optional `## Phased-project settings` section in the user's `~/.claude/CLAUDE.md`: Owner, Work root, Vault root, Vault projects folder, Method note, OS modifications log, Reference implementation, Project aliases. `SKILL.md` was rewritten without personal history: each rule keeps a one-line reason, and model advice uses aliases.
  - **Generic `/phx`:** no paths or aliases baked in (aliases come from settings), guide by GitHub URL, install hint and stop when `phx` is missing, no-systemd advice. Every safety rule is kept.
  - **New docs and examples:** `examples/CLAUDE.user.md` (settings plus standing rules, each marked optional) and `docs/PHX_GETTING_STARTED.md` (pieces with a diagram, prerequisites, plugin / manual / `phx` install, first-project walkthrough, safety model, update/uninstall, troubleshooting, what is optional).
  - **Docs updated:** README "Use PHX yourself" and Requirements, user guide (install from git, no-`ai-provider`/notification/systemd section, `/phx` from the plugin), SECURITY (what the plugin lets agents do, the bypass caveat; S1 no longer names a personal path), threat model T19, architecture (12a section), CONTRIBUTING (changing the skill), `CLAUDE.md` rule 7, shared instructions layout. ADR-0024 and spec amendment R23.
  - **Tests:** `tests/plugin_render.py` (reference renderer, tests only) and `tests/test_plugin_package.py`, 32 tests: manifests and version match, every template rendered with full and empty settings, deny-list, fixed contract lines, the author's render against the pre-12a fixtures (`tests/fixtures/skill_pre12a/`), and a fresh-`HOME` manual install that runs the guide's own commands.
- **Regression check (task 8):** templates rendered with Nick's settings, compared with his pre-phase live copies (backup):
  - 8 of 10 are byte-identical, including `phase-command.md` and `phase-add-command.md`.
  - `CLAUDE.md`: the git-authority heading loses its date, "(standing instruction from Nick, 2026-10-26 08:44 CDT)" → "(standing instruction from Nick)".
  - `_shared-instructions.md`: "OSMods documentation updated…" → "OS-modification log (`/home/nick/Documents/04 Resources/OSMods/`) updated…".
  - `PHX-CONTRACT: 1`, step 0, `PHX-CHECK-DONE`, the "Hands-off mode" section and `PHX-RESULT` are identical, with and without settings.
  - `phx plan` output is identical before and after for this repo and MeetingMaster3 (read-only).
- **Nick's install (ADR-0023):** backups in `~/.claude/backups/phx12a-20261027-0533/` (skill directory, `phx.md`, `CLAUDE.md`, playbook). A `## Phased-project settings` section was appended to `~/.claude/CLAUDE.md`; the existing rules were byte-compared unchanged. `~/.claude/skills/phased-project` and `~/.claude/commands/phx.md` are now symlinks into the main checkout, and the old live copies were moved into the backup directory (`*.live-moved`). To make the targets exist, the branch was fast-forwarded into local `main` first. Verified without tokens: the links resolve, and this running session reloaded the skill with its new description.
- **Stranger `phx` install (owner question 9):** `uv tool install git+https://github.com/antonizick/PhaseHypervisor` in a scratch `HOME`/`UV_TOOL_DIR`/`UV_TOOL_BIN_DIR`/`UV_CACHE_DIR`. It installed phx 0.1.0 and `phx plan` worked. Scratch removed; Nick's editable install untouched.
- **Deviations:**
  - (1) Plugin names are namespaced with no opt-out (`/phased-project:phased-project`, `/phased-project:phx`). Accepted and documented per owner question 12; manual copies and Nick's symlinks keep the short names.
  - (2) The skill's trigger phrase "set this up like MeetingMaster3" became "set this up as a phased project"; MeetingMaster3 stays the reference through the settings.
  - (3) `/phx` aliases moved into a `Project aliases` setting, so Nick's `MM3`/`CL`/`OCC`/`YTPL2` keep working.
  - (4) Out-of-scope fix, test only: `test_phx_stop_command_against_a_real_process` failed under a hands-off session because it inherited `PHX_AUTO=1`. Its contract check now drops that variable.
  - (5) `claude plugin validate` is not added to CI, because Claude Code is not installed on the runners. The package tests cover the manifests offline.
- **Follow-ups:**
  - Tag `v0.2.0` and a GitHub Release need Nick's yes (ADR-0023: on yes, one commit bumps `pyproject.toml`, `plugin.json` and CHANGELOG to 0.2.0, then the tag).
  - Optional plugin icon, which the directory listing wants.
  - Regenerating MM3/CL/OCC/YTPL2 commands from the generic templates (out of scope; not needed, they render the same for Nick).
  - `src/phx/vault.py` docstring still says "Nick's Obsidian vault" (cosmetic).
  - macOS `--detach` and a launcher setting (spec says follow-up).
- **Tests:** 523 passed, 1 skipped (`PHX_AUDIT_DIR` unset); ruff check, ruff format --check, mypy --strict src and pre-commit (detect-secrets) clean.

### 2026-10-31 10:06 CDT: Planning: phases 12b and 12c inserted (Planned)
- **Timeline:** started 2026-10-31 10:00 CDT · finished 2026-10-31 10:06 CDT
- **Request (Nick, via `/phased-project`):** now that project docs log timestamps, the implementation plan and final report should carry an easy-to-read visual timeline of when planning and each phase started and stopped, kept up to date during the build; technology open, but world-class and as simple and reliable as possible.
- **Grounding:** the data already exists (Timeline bullets since 2026-10-20; 15 in this plan). The only picture is the hand-drawn Mermaid gantt in `docs/PHX_FINAL-REPORT.md` §5, where overnight gaps squash 1–25-minute phases. Older repos have partial bullets ("started not recorded", bare dates), so git fallbacks and an "approximate" marking are needed. `src/phx/plan.py:parse_phase_table` takes the first table with Phase and Status columns, so the generated block goes after the phase table with no Status column. `rsvg-convert` and `chromium` are present for previews; `mmdc` is not.
- **Decisions (ADR-0025):** generated, never hand-drawn: one stdlib Python script in the skill, copied into each repo. It produces both an SVG (main image) and a Mermaid gantt plus summary table in a marked block (Nick chose "both"). It runs only on `main`, so parallel branches never conflict over it. Rollout covers the skill, PHX and a recipe (12b) **and** a retrofit of MM3/CL/OCC/YTPL2 (12c), as Nick chose. It was split in two to keep each session focused.
- **Placement:** 12b after 12a (it changes the skill 12a made the source); 12c after 12b (it applies 12b's recipe). Nothing not-started to rewire. Both are Gate `review`: 12b changes Nick's live skill and has a preview checkpoint (his standing preference to review visuals before they go live); 12c touches four other repos (as Phase 09).
- **Model:** see Model rationale (Opus 5.5 for 12b, Sonnet 5.5 for 12c).
- **Owner questions:** none open. The 12b preview approval is a checkpoint inside the phase (block-with-question if hands-off), not a pre-decision.
- **Files:** `prompts/PHX_phase-12b-visual-timeline.md`, `prompts/PHX_phase-12c-timeline-rollout.md` (new); this plan (rows, graph, model rationale, Last updated); `docs/PHX_DECISIONS.md` (ADR-0025); vault note `02 Projects/PHX Implementation Plan.md`.

### 2026-10-31 10:53 CDT: Phase 12b: Visual project timeline (⛔ Blocked)
- **Timeline:** started 2026-10-31 10:27 CDT (claim commit 747de43) · blocked 2026-10-31 10:53 CDT to 2026-10-31 11:18 CDT
- **Model:** ran as claude-opus-5-5 (auto mode; plan lists Opus 5.5)
- **Question:** #17: preview approval (task 8; the planned checkpoint per owner question 13 / ADR-0026). Previews in `/home/nick/.cache/phx-12b-preview/`.
- **Done (branch `phase-12b-visual-timeline`, worktree `../PhaseHypervisor-phase-12b`, head `9dfe28e`):** tasks 1–7 and 9. Generator `plugins/phased-project/skills/phased-project/scripts/phase_timeline.py` (+ byte-identical `scripts/` copy); skill sections "Visual timeline" and "Adding the visual timeline to an existing repo"; templates (plan and vault-note markers, shared instructions §4a with refreshes after merge/⛔/resume as their own commits so contract 1 text is unchanged, `/phase status --check`, `/phase-add` refresh); PHX plan, final report §5 (hand-drawn chart removed) and vault note markers; PHX maintenance lines; ADR-0027, spec R24, CHANGELOG, README, architecture, getting-started, CONTRIBUTING, playbook §2b, 12c prompt. `phx plan` byte-identical on scratch copies of all five repos. 550 tests pass; ruff, format, mypy, pre-commit clean (pre-commit fix: `.phx/preflight.json` fingerprints excluded from detect-secrets, baseline rescanned; it failed on `main` before this phase).
- **Self-review fixes before asking:** session widths ∝ √length (PHX 01–05 were 1–4 px), git fallbacks restricted to real phase-work commits and never for ⬜ phases (MM3 16 was picked up from a prompt edit), commit-burst finish instead of "until the next claim" (MM3 15h was 6 days), late merges as a label not a tail (YTPL2 02 glued two sessions), adaptive break width (MM3 has 10 sessions), zone names from the plan text (CL showed UTC-05:00).
- **Remains on resume:** apply Nick's answer; then close-out: merge, run `python3 scripts/phase_timeline.py --write --vault-note "/home/nick/Documents/02 Projects/PHX Implementation Plan.md"` on `main` and commit `docs(plan): refresh timeline`; `--check` on `main`; record the preview outcome in ADR-0027 and the approval timestamp here; vault note row and log.

### 2026-10-31 11:20 CDT: Phase 12b: Visual project timeline (✅ Complete)
- **Timeline:** started 2026-10-31 10:27 CDT (claim commit 747de43) · finished 2026-10-31 11:20 CDT · merged 2026-10-31 11:20 CDT · blocked 2026-10-31 10:53 CDT to 2026-10-31 11:18 CDT
- **Model:** ran as claude-opus-5-5 (auto mode; plan lists Opus 5.5)
- **Preview approval:** owner question 17 answered "approved" at 2026-10-31 11:17 CDT; no changes requested, so nothing was changed after the review. Recorded in ADR-0027 ("Preview outcome").
- **Built:** everything listed in the ⛔ entry above (tasks 1–9): generator ![PHX timeline](docs/PHX_TIMELINE.svg)

*Generated from the Phase Log Timeline bullets and git, as of 2026-10-31 11:18 CDT. ≈ marks a time inferred from git or a heading. Idle gaps over 60 min start a new chart below and are collapsed in the image. Regenerate with `python3 scripts/phase_timeline.py --write`; do not edit by hand.*

```mermaid
gantt
    title PHX session 1, 2026-10-26 08:27 to 10:23 CDT
    dateFormat YYYY-MM-DD HH:mm
    axisFormat %H:%M
    section Planning
    Planning & spec refinement :done, p00, 2026-10-26 08:27, 2026-10-26 08:35
    section Phases
    01 Repository foundation & governance :done, p01s1, 2026-10-26 08:50, 2026-10-26 08:51
    02 Python scaffold, CLI skeleton & CI :done, p02s1, 2026-10-26 08:53, 2026-10-26 08:57
    03 Hands-off /phase contract & standing rules :done, p03s1, 2026-10-26 08:58, 2026-10-26 09:06
    04 Plan parser & eligibility engine :done, p04s1, 2026-10-26 09:09, 2026-10-26 09:24
    05 Session runner & exit classifier :done, p05s1, 2026-10-26 09:27, 2026-10-26 10:23
```

```mermaid
gantt
    title PHX session 2, 2026-10-26 15:16 to 23:46 CDT
    dateFormat YYYY-MM-DD HH:mm
    axisFormat %H:%M
    section Phases
    06 Verifier & recovery :done, p06s2, 2026-10-26 15:16, 2026-10-26 15:37
    07 Supervisor loop, state & notifications :done, p07s2, 2026-10-26 16:08, 2026-10-26 16:33
    08 Preflight question sweep :done, p08s2, 2026-10-26 16:43, 2026-10-26 17:01
    09 Roll out to existing projects :done, p09s2, 2026-10-26 17:08, 2026-10-26 17:17
    10 Pilot runs & tuning :done, p10s2, 2026-10-26 17:35, 2026-10-26 22:22
    11 Hardening, security review & QA :done, p11s2, 2026-10-26 23:03, 2026-10-26 23:46
```

```mermaid
gantt
    title PHX session 3, 2026-10-27 04:34 to 05:47 CDT
    dateFormat YYYY-MM-DD HH:mm
    axisFormat %H:%M
    section Planning
    +12a Phase 12a inserted :done, plan1, 2026-10-27 05:11, 2026-10-27 05:16
    phx preflight :milestone, pf064a25a, 2026-10-27 05:28, 0m
    section Phases
    12 Release v0.1.0 :done, p12s3, 2026-10-27 04:34, 2026-10-27 04:40
    12a Shareable method package :done, p12as3, 2026-10-27 05:31, 2026-10-27 05:47
```

```mermaid
gantt
    title PHX session 4, 2026-10-31 10:00 to 10:52 CDT
    dateFormat YYYY-MM-DD HH:mm
    axisFormat %H:%M
    section Planning
    +12b, 12c Phases 12b and 12c inserted :done, plan2, 2026-10-31 10:00, 2026-10-31 10:06
    phx preflight :milestone, pfe4af278, 2026-10-31 10:21, 0m
    section Phases
    ≈ 12b Visual project timeline :done, p12bs4, 2026-10-31 10:27, 2026-10-31 10:52
```

| Phase | Name | Started | Finished | Merged | Active | Blocked | Claim |
|---|---|---|---|---|---:|---:|---|
| 00 | Planning & spec refinement | 2026-10-26 08:27 CDT | 08:35 |  | 8 m |  | n/a |
| +12a | Phase 12a inserted | 2026-10-27 05:11 CDT | 05:16 |  | 5 m |  | n/a |
| plan | phx preflight | 2026-10-27 05:28 CDT |  |  |  |  | n/a |
| +12b, 12c | Phases 12b and 12c inserted | 2026-10-31 10:00 CDT | 10:06 |  | 6 m |  | n/a |
| plan | phx preflight | 2026-10-31 10:21 CDT |  |  |  |  | n/a |
| 01 | Repository foundation & governance | 2026-10-26 08:50 CDT | 08:51 | 08:51 | 1 m |  | `792294d` |
| 02 | Python scaffold, CLI skeleton & CI | 2026-10-26 08:53 CDT | 08:57 | 08:57 | 4 m |  | `462d097` |
| 03 | Hands-off `/phase` contract & standing rules | 2026-10-26 08:58 CDT | 09:06 | 09:06 | 8 m |  | `a7d072b` |
| 04 | Plan parser & eligibility engine | 2026-10-26 09:09 CDT | 09:24 | 09:24 | 15 m |  | `ee4491c` |
| 05 | Session runner & exit classifier | 2026-10-26 09:27 CDT | 10:23 | 10:23 | 56 m |  | `7ecc3a4` |
| 06 | Verifier & recovery | 2026-10-26 15:16 CDT | 15:37 | 15:37 | 21 m |  | `81e5199` |
| 07 | Supervisor loop, state & notifications | 2026-10-26 16:08 CDT | 16:33 | 16:33 | 25 m |  | `38ca68a` |
| 08 | Preflight question sweep | 2026-10-26 16:43 CDT | 17:01 | 17:01 | 18 m |  | `6fa55bb` |
| 09 | Roll out to existing projects | 2026-10-26 17:08 CDT | 17:17 | 17:17 | 9 m |  | `661c1bf` |
| 10 | Pilot runs & tuning | 2026-10-26 17:35 CDT | 22:22 | 22:22 | 4 h 47 m |  | `040388b` |
| 11 | Hardening, security review & QA | 2026-10-26 23:03 CDT | 23:46 | 23:46 | 43 m |  | `45f24e0` |
| 12 | Release v0.1.0 | 2026-10-27 04:34 CDT | 04:40 | 04:42 | 6 m |  | `2d55bfb` |
| 12a | Shareable method package | 2026-10-27 05:31 CDT | 05:47 | 05:47 | 16 m |  | `76f9f5e` |
| 12b | Visual project timeline | 2026-10-31 10:27 CDT | ≈ 10:52 | not merged yet | 25 m |  | `747de43` |

**Totals:** elapsed 5 d 2 h (first recorded start to 2026-10-31 11:18 CDT) · active phase time 8 h 54 m (sum over phases) · blocked or paused 0 m · idle 4 d 13 h in 3 gap(s) over 60 min.

**Not started:** 12c. in the skill and the repo (byte-identical), "Visual timeline" and migration skill sections, template markers and maintenance lines, PHX plan/final report/vault note blocks, ADR-0027, spec R24, docs. The timeline block is filled by the refresh on `main` after the merge (`docs(plan): refresh timeline`), never on the branch.
- **Deviations:** none beyond those in the ⛔ entry (pre-commit: `.phx/preflight.json` excluded from detect-secrets).
- **Follow-ups:** Phase 12c retrofits MM3, CL, OCC and YTPL2 with the migration recipe.
- **Tests:** 549 passed, 1 skipped (audit test needs `PHX_AUDIT_DIR`); ruff, ruff format, mypy clean; `phx plan` on this repo unchanged apart from the 12b status.

### 2026-10-31 11:30 CDT: Phase 12c: Timeline rollout to existing projects (✅ Complete)
- **Timeline:** started 2026-10-31 11:26 CDT (claim commit `23ef332`) · finished 2026-10-31 11:30 CDT · merged 2026-10-31 11:30 CDT
- **Model:** ran as claude-sonnet-5-5 (auto mode; plan lists Sonnet 5.5)
- **Built:** the 12b recipe applied unchanged to the four idle repos: `scripts/phase_timeline.py` (byte-identical to the skill's copy), `## Timeline` markers in the plan (and the final report, CL only) and the vault note, maintenance lines in the shared instructions (§1b step 3, resume, close-out item, new §4a), `/phase` (drift check) and `/phase-add` (refresh), generated SVG and blocks, one ADR with index row, one vault log line. Skill migration section gained a generic "Retrofit results" note; CHANGELOG updated.
- **Inventory (task 1):** all four idle (no `🔄` row, clean `main` apart from untracked files, no worktrees, no `phx` lock for them). None has a git remote, so nothing was pushed.

| Repo | Idle? | Adoption commit | Pushed? | Oddities |
|---|---|---|---|---|
| MM3 | yes | `873499d` (ADR-0054) | no remote | 3 untracked scripts in `main` left alone (owner question 16); older entries "started not recorded" → many dashed bars; phases 01-03, 05 and four planning dates "not shown" (no usable times) |
| CL | yes | `a365abe` (ADR-0039) | no remote (planning repo stays local by its own rule) | Only repo with a final report: no timeline section, so a new `## Timeline` was appended at its end; all bars approximate; one planning date not shown |
| OCC | yes | `ffe159d` (ADR-0038) | no remote | Exact times, one blocked/paused span drawn hatched; pre-existing gap: ADR-0037 has no row in the ADR index (not repaired, out of scope) |
| YTPL2 | yes (paused after Phase 03) | `58ee53f` (ADR-0024) | no remote | Only phases 00-03 drawn; 04-13 listed "Not started" |

- **Checks (tasks 3 and 5):** every SVG rendered to PNG and read (`/tmp/phx12c/*.png`); each shows only phases that exist in its Phase Log, approximate bars dashed, none invented. `--check` exits 0 and `git status` shows no tracked changes in all four; `phx plan <repo>` is identical to the saved pre-change output for all four. No generator bug found, so the script and its tests are unchanged.
- **Deviations:** none. Pre-commit hooks ran and passed in OCC and YTPL2.
- **Follow-ups:** the four repos have no remote; push when Nick creates one. OCC ADR index misses ADR-0037's row.
- **Tests:** 549 passed, 1 skipped (audit test needs `PHX_AUDIT_DIR`); ruff, ruff format, mypy clean.

### 2026-10-31 19:26 CDT: Planning: phase 12d inserted (Planned)
- **Timeline:** started 2026-10-31 19:20 CDT · finished 2026-10-31 19:26 CDT
- **Request (Nick, 2026-10-31 19:18 CDT):** while PHX runs, a log entry every five minutes or so saying what it is working on, how it is going and how long the current phase has left, because a long run gives no feedback and no reassurance that it is not stuck; he was open to a better mechanism than log lines.
- **Grounding (2026-10-31 19:24 CDT):** `runner.run_session` already passes every stream event to `on_event` (`runner.py:503`) and parses per-message usage (`runner.py:248`) but only tallies it at the end (`runner.py:519`); `supervisor._heartbeat` (`supervisor.py:766`) saves `state.last_event` every 30 s and discards the event; `state.json` is written atomically but holds no activity; `cli.COMMANDS` (`cli.py:42`) is the registry every subcommand enters, and `tests/test_cli.py:18` asserts each has a parser; `Config` (`paths.py:13`) rejects unknown or mistyped keys, and preflight staleness covers phase rows and open questions only, so a new key is safe; `fake_agent.py` emits no `tool_use` block yet, so a progress test has no event shapes to read until this phase adds them; `phase_timeline.py:parse_phase_log` wants the Timeline bullet first after the heading.
- **Scope (Nick's choice, 2026-10-31 19:22 CDT):** A + B + C — periodic `progress` events in `run.jsonl`, a richer `phx status`, and a new `phx watch`. Option D (self-replacing desktop notifications) was offered and declined; it stays out of scope so a later phase must ask again.
- **Placement:** 12d after 12c, the last inserted phase; nothing not-started to rewire. Gate `review`: the change touches the runner and supervisor hot paths and adds a user-facing command, and Nick wants to look at a real `watch` before it settles.
- **Model:** Opus 5.5 (Model rationale): a new event model feeding two surfaces, a stall heuristic and an honest ETA, where a false "all is well" is worse than silence, on hot paths that must stay behaviourally identical.
- **Decisions (ADR-0028):** zero-LLM derivation from events already parsed; `progress_interval_s` default 300 plus an immediate event on a stage change; steps counted per completed tool; an ETA that is always a range with its sample size, or an explicit "no estimate yet"; one stall `warning` per quiet spell at half the idle timeout, naming the tool in flight; a `progress` block in `state.json` through the existing heartbeat; no notification changes; no behavioural change to launch, classify, verify or recover.
- **Owner questions:** none open. The declined notification is recorded in ADR-0028 rather than as a question.
- **Files:** `prompts/PHX_phase-12d-progress-heartbeat.md` (new); this plan (row, graph, model rationale, Last updated, this entry); `docs/PHX_DECISIONS.md` (ADR-0028, index row); vault note row and log line.

### 2026-10-31 20:28 CDT: Phase 12d: Run progress heartbeat, `phx status` and `phx watch` (✅ Complete)
- **Timeline:** started 2026-10-31 19:34 CDT (claim commit 56308ba) · finished 2026-10-31 20:28 CDT · merged 2026-10-31 20:28 CDT
- **Model:** ran as xiaomi/mimo-v2.6-pro (manual session; plan lists Opus 5.5 — at the model check Nick chose to continue on this model, 2026-10-31 19:33 CDT)
- **Built:** `src/phx/progress.py` (pure, stdlib-only `ProgressTracker`/`ProgressSnapshot`: tool-trail stages `starting`/`working`/`testing`/`finishing`/`unknown`, step counts from **completed** `tool_result`s bucketed edit/write/bash/read/grep/glob/other, per-message token dedupe by message id, result cost, `plan_durations` from the Phase Log Timeline bullets with blocked spans subtracted (the timeline's Active semantics), `eta_text`/`median` (always a range with sample size, or an explicit "no estimate yet"), redacted and truncated tool/text descriptions, `progress_reason`/`progress_fields`, `fmt_dur`/`fmt_tokens`); runner hooks `on_progress`/`tracker` (cadence: at most every `progress_interval_s`, at once on a stage change) and the stall `warning` (once per quiet spell at half `idle_timeout_s`, naming the tool in flight and its age); `state.Progress` (optional; pre-12d `state.json` loads unchanged) plus `PhaseTotals.wall_s` (ETA fallback sample); supervisor per-attempt tracker, `_progress` (logs the `progress` event; state saves stay on the 30 s heartbeat — one save path), the "waiting for capacity, wakes at …" block during limit waits and clearing at session end; config `progress_interval_s` (default 300, `ValueError` for ≤ 0, no preflight-staleness impact); `phx status` `Doing:` lines and a `progress` key in `--json`; new `phx watch <repo>` (one line redrawn with `\r`, amber + `⚠` on a stall, transition notices with the `phx resume`/`phx answer` hint, `--json`, clean exit 0 on finished/stopped/failed/Ctrl-C, safe on no run, non-TTY and old state); fakes: `PHX_FAKE_TOOLS` tool chatter (incl. an unanswered tool for `hang`) and `PHX_FAKE_DELAY` in `fake_agent.py`, stream fixtures `progress_tools.jsonl`/`stall.jsonl`; 40 new tests (`tests/test_progress.py` 26, `test_runner` 4, `test_supervisor` 2, `test_cli` 6, `test_paths` 2); docs: user guide (status lines, new "`phx watch`: keep an eye on it", event list `progress`+`warning`, config row), README, architecture (12d section, runner diagram, components, state row), shared-instructions layout, CHANGELOG; ADR-0029.
- **Deviations:** (1) model above. (2) `watch_signature` includes the stall flag — the live smoke showed that without it a non-TTY `watch` never prints the amber change. (3) The ETA refuses sub-90-second samples (`no useful estimate yet (completed phases are too short to compare)`) instead of printing "~0s of ~0s typical left". (4) Out-of-scope table repair: the ADR index row for ADR-0027 was missing its Status/Phase cells (a 12b slip); completed while appending ADR-0029.
- **Manual checks (fake-agent runs in scratch repos, fakes only, no tokens):** mid-run `phx status` showed the `Doing:` lines (activity, stage, steps, tokens/cost, `last event 1s ago`, ETA); `phx watch` redrew live frames (`01 attempt 1 · 1s elapsed · unknown · no activity yet · 0 steps · 0 tokens · evt 2s ago · no estimate yet (first phase in this plan)`), exited 0 on finish and on Ctrl-C; `phx log` `progress` reasons read alone (`phase 01 attempt 1, 2s elapsed · running uv run pytest · 2 steps (1 edit, 1 read) · 330 tokens · no estimate yet (first phase in this plan)`); with `PHX_FAKE_HANG` and `.phx/config.toml` `idle_timeout_s = 8`, one `warning` per attempt named the tool (`running uv run pytest (4s) — no event for 4s`), the watch frame turned `⚠`-labelled (amber in a TTY) and the session timed out exactly as before (ladder → paused). A hook-on vs hook-off fake session logs byte-identical `session_end` token/cost totals (test).
- **Follow-ups:** the plugin's `/phx` command (`plugins/phased-project/commands/phx.md`) does not list `watch` (outside this prompt's doc scope); `phx watch` polls every ~5 s, so a progress window shorter than that can sit between frames; `state.progress` refreshes through the 30 s heartbeat, so the named activity can lag by up to 30 s while ages tick every poll; desktop progress notifications stay declined (ADR-0029 records it for later phases).
- **Tests:** 589 passed, 1 skipped (audit test needs `PHX_AUDIT_DIR`); ruff check, ruff format --check and mypy --strict src clean; coverage 95 % overall (Phase 11 level).

### 2026-11-05 02:28 CST: Planning: phase 12e inserted (Planned)
- **Timeline:** started 2026-11-05 02:24 CST · finished 2026-11-05 02:28 CST
- **Request (Nick, 2026-11-05 02:24 CST):** punch up the README and push it to GitHub. It lacks the benefits of PHX: immaculate documentation, quick-reference charts of the stages of each phase, and the timeline of planning and implementation including idle and blocked gaps, his favourite feature. Include example images; P11's implementation plan is a good example.
- **Grounding (2026-11-05 02:26 CST):** the README has no benefits section and no embedded image. `project1111/docs/P11_TIMELINE.svg` shows the planning lane, two collapsed idle gaps and Phase 17's 8 h 37 m hatched block. P11's plan and spec said private (H13), but it is PUBLIC by Nick's own later change (P11 owner question 21). The deny-list does not cover the README. Of the plans, only P11, MM3 and PHX resolve as public repos.
- **Scope:** one docs phase: rewrite the README's opening, a real P11 snapshot, a native status-table excerpt, tighten `Usage` into a command table, render, push, confirm on github.com. No code, tag, release or change to other repos.
- **Placement:** 12e after 12d, the last phase; nothing not-started to rewire. Gate `review`: it publishes text on the public front page. P11 phase 17f is `🔄 In progress` in another repo, so the snapshot is taken from P11's `origin/main` at run time; no file overlap.
- **Model:** Sonnet 5.5 (Model rationale): well-specified public documentation with no code.
- **Decisions (ADR-0031):** P11's timeline unedited as the lead example; neutral benefits section plus a short first-person note signed with the handle only. Native Markdown excerpt for the status chart and copying rather than hotlinking are defaults the phase may justify changing.
- **Owner questions:** none open.
- **Files:** `prompts/PHX_phase-12e-readme-benefits.md` (new); this plan (row, graph, model rationale, Last updated, this entry); `docs/PHX_DECISIONS.md` (ADR-0031, index row); vault note row and log line; timeline.

### 2026-11-05 02:45 CST: Phase 12e: README benefits and examples (✅ Complete)
- **Timeline:** started 2026-11-05 02:35 CST (claim commit 03b2394) · finished 2026-11-05 02:45 CST · merged 2026-11-05 02:45 CST
- **Model:** ran as claude-sonnet-5-5 (manual session; plan lists Sonnet 5.5)
- **Built:** README opening rewritten (promise, status line, `## Why use it` with the three benefits in Nick's order, status-table excerpt with stage legend, embedded P11 timeline with what-to-look-at list and totals, PHX's own timeline in `<details>`, a note signed `antonizick`, what `phx` adds, the bypassed-permissions warning); `Usage` is a command table including `phx watch`; phase-number noise trimmed from the document table. `docs/images/PHX_example-P11-timeline.svg` is byte-identical to P11 `origin/main` (`bccc1f2`, as of 2026-11-05 01:52 CST; no paths or names inside).
- **Deviations:** the excerpt shows ✅ and ⬜ rows only: P11 had no 🔄 or ⛔ row at snapshot time, and the chart shows Phase 17f as not started, which was true. P11's phase 17h bar looks long (7 h 16 m) because its finish was recorded late; kept unedited per ADR-0031.
- **Checks:** every relative link and image resolves; the five P11 links return 200; rendered with `gh api markdown` in Chromium at 900 px and 390 px, light and dark: table, image and `<details>` display; the grep for personal names/email/paths finds nothing; every fact removed from `Usage` is in `docs/PHX_USER_GUIDE.md`.
- **github.com check (2026-11-05 02:50 CST):** the live page serves the new README ("Why use it", the three benefit sections, the `<details>` block); the embedded SVG is served as `image/svg+xml` and the rendering was checked locally. A headless-browser screenshot of github.com timed out, so the page was confirmed from its HTML and the SVG response rather than visually. `gh repo view` still reports PUBLIC; tags unchanged (`v0.1.0` only); no release created.
- **Follow-ups:** `phx watch` still missing from `docs/PHX_GETTING_STARTED.md` and the plugin's `/phx` command.
- **Tests:** 594 passed, 1 skipped; ruff check, ruff format --check and mypy --strict src clean; `phase_timeline.py --check` exits 0.

### 2026-11-05 04:05 CST: Planning: phase 12f inserted (Planned)
- **Timeline:** started 2026-11-05 03:30 CST · finished 2026-11-05 04:05 CST
- **Request (Nick, 2026-11-05 03:30 CST):** a `phx report` command for trend analysis capturing resource consumption and AI model and time utilization, which also makes optimization recommendations as required. It follows his README request for trend lines by month, quarter and year, and for detailed resource telemetry that supports post-project analysis.
- **Grounding (2026-11-05 03:35 CST):** `run.jsonl` already holds what is needed: `session_end` has duration, tokens by kind, `cost_usd` (list price, `costBasis: list`) and per-model usage; `launch` has the model alias and provider; `wait_start`/`wait_end`, `retry`, `timeout` and `verify` carry the rest. 61 sessions across 6 repos so far, no log rotation, nothing aggregates it. Manual `/phase` sessions leave no tokens or cost. The state root also holds the `phx-pilot` sandbox, so filters are needed. The public README gained a sentence that PHX has no trend report; 12f must correct it.
- **Scope:** one phase: loader, aggregation model with defined metrics, period buckets with trends, eight deterministic recommendation rules with one threshold table, the `phx report` command, `--json`, Markdown and vault note, four SVG charts, docs and README, a read-only real-data check.
- **Placement:** after 12e (the last phase); nothing not-started to rewire (release 12 is already complete). Gate `review`: Nick should look at the first real report and its recommendations.
- **Model:** Opus 5.5 (Model rationale): aggregation correctness and advice quality.
- **Decisions (ADR-0032):** deterministic rules only, no LLM; terminal, JSON, Markdown/vault and SVG outputs; `run.jsonl` only, no transcripts; honest about manual sessions and list-price cost. Phase 12f defaults left to the phase: package layout, exact rule thresholds, vault folder `04 Resources/PHX Reports/`.
- **Owner questions:** none open.
- **Files:** `prompts/PHX_phase-12f-resource-report.md` (new); this plan (row, graph, model rationale, Last updated, this entry); `docs/PHX_DECISIONS.md` (ADR-0032, index row); vault note row and log line; timeline.

### 2026-11-05 04:58 CST: Phase 12f: `phx report`, resource trends and optimization recommendations (✅ Complete)
- **Timeline:** started 2026-11-05 04:38 CST (claim commit 54989ce) · finished 2026-11-05 04:58 CST · merged 2026-11-05 04:58 CST
- **Model:** ran as claude-opus-5-5 (interactive session; plan lists Opus 5.5)
- **Built:** `src/phx/report/` (`load.py`, `model.py`, `rules.py`, `render.py`, `svg.py`) and `phx report [<repo>…] [--all] [--by month|quarter|year] [--since X] [--until Y] [--exclude …] [--state-root PATH] [--top N] [--json] [--markdown [PATH]] [--svg DIR] [--vault]`. Tolerant loader, one `Totals` class at every grouping, period trends with `n/a` rules, rules R1 to R8 with all thresholds in one table, schema 1 JSON, Markdown, a never-overwriting vault note, four deterministic SVG charts. Docs: user guide section (definitions, rules, synthetic example, JSON), README sentence and command row, architecture, shared layout tree, CHANGELOG, spec amendment R25, ADR-0033.
- **Deviations (ADR-0033):** the real logs disproved the prompt's plain sums.
  - `cost_usd` and `usage.models` are running totals across `--resume` of one session ID, so each run is charged the per-model increase; a killed run's tokens are removed from the next increase and its cost lands on the next run.
  - `costBasis: unknown` figures are Claude Code's fallback rate, so they are marked `~` and their amount stated.
  - A verification killed by a signal is only resolved by `session_dropped` on resume, so that counts as a completion; repeats are deduplicated by "a session since the last completion", not per run, because a resume is a new run.
  - R3 points at the plan's rationale rather than citing it, since the reporter reads only `run.jsonl`. `PhaseTotals.wait_s` was not needed: every real wait has a `wait_end`, or a `wait_stopped` that ends it.
  - Also: `.gitignore` gained a narrow exception for `tests/fixtures/report/state/*/run.jsonl`, and `tests/test_progress.py:189` gained a `pragma: allowlist secret`, because pre-commit was already failing on a 12d synthetic key. The git hook is not installed in this clone, so the scan runs only on `pre-commit run` and in CI.
- **Real-data check (read-only, pilot excluded):** 49 sessions, 24 phases completed. An independent script sharing no code with the reporter confirmed: total cost $378.71 (sum of each chain's last total), 24 completed phases (distinct verified or dropped-✅ phases), and the top model's share at 48.3% ($182.91). `phx report --all` takes about 0.5 s. No file under the state root changed (`find -newermt` empty). `git grep` of `src/phx/report*` finds no provider call; its only `http` is the SVG namespace.
- **Fired on the reference data:** R1, R2, R3, R6 (R2: 29% of cost, 50% of active time; R6: 5 idle kills, all 3 phases later completed). R4, R5, R7 and R8 stayed silent or reported too little data.
- **Follow-ups:**
  - **`PhaseTotals`, `phx status`, `run_end` and the vault run summary still sum running totals**, so they overstate resumed phases: $507.29 from `run_end` against $378.71 attributed on the reference data, 34% high. Fixing them was out of scope (the prompt forbids changing how runs log); the report's header states the gap. Past Log lines in vault notes carry the inflated figures. Suggested as a new phase.
  - Non-priced spend ($229.22 of the total) needs OpenRouter's real prices to mean anything; the prompt puts pricing out of scope.
  - `pre-commit install` is not set up in this clone.
- **Tests:** 693 passed, 1 skipped (the opt-in redaction audit), 99 of them new in `tests/test_report.py`. Coverage: `report/` 94 to 99% per file. ruff, ruff format, mypy --strict and pre-commit all clean. Charts rendered in Chromium at 830 px in light and dark and looked at.

### 2026-11-05 05:21 CST: Planning: phase 12g inserted (Planned)
- **Timeline:** started 2026-11-05 05:19 CST · finished 2026-11-05 05:21 CST
- **Request:** Nick asked that `phx report` also summarise the projects and give their descriptions for the period it covers.
- **Scope:** a Projects section with each description and the phases active in the window, in terminal, Markdown, vault and additive JSON. Resource figures, rules and charts do not change.
- **Placement:** after 12f, which it extends; nothing else is not started, so no dependents to rewire. Gate `review`: Nick should read the real descriptions.
- **Model:** Opus 5.5 (Model rationale): untrusted repo text in output, time-zone-aware windows over two sources, and totals that must not move.
- **Decisions:** ADR-0034, by Nick 2026-11-05 05:21 CST: README opening as the description with no config key; `phx` and manual phases both listed, manual tagged as time only and kept out of every total. No open owner questions.
- **Grounding notes:** three state directories have no `run_start`, so the prompt adds a work-root fallback. `parse_phase_log` lives in `scripts/`, outside the wheel, so `src/phx` needs its own small parser. README openings come in three shapes, one starting with an HTML image block.
- **Files:** `prompts/PHX_phase-12g-project-summaries.md` (new), this plan (row, graph, model rationale, Last updated), `docs/PHX_DECISIONS.md` (ADR-0034), vault note.

### 2026-11-05 05:41 CST: Phase 12g: `phx report` project summaries for the period (✅ Complete)
- **Timeline:** started 2026-11-05 05:23 CST (claim commit 7887915) · finished 2026-11-05 05:41 CST · merged 2026-11-05 05:41 CST
- **Model:** ran as claude-opus-5-5 (interactive session; plan lists Opus 5.5)
- **Built:** `src/phx/report/projects.py`: `describe`, `clean`, `inert`, `parse_phase_log`, `find_repos`, `merge_phases`, `gather`. `PhaseWork` and `ProjectSummary` in `model.py`, a Projects section first in terminal and Markdown, an additive `project_summaries` JSON key, a caveat line, and `--no-repos`. `repo_paths` is gone; `write_vault` takes the looked-up repos. Docs: user guide, README, architecture, threat model T21, spec R26, `load.py` docstring, layout tree.
- **Deviations from the prompt (all within ADR-0034):**
  - Names and log come from `locate_plan`, `show_main` and `parse_phase_table`, not `load_plan`, which runs one `git show` per phase prompt and would break "one `git show` per file". Each project costs an `ls-tree`, plus the README and the plan.
  - Extractor tuned on real READMEs: a bold tagline outranks prose past the first `##` heading, and one- or two-word label lines (`Status: …`) and link-only lines are skipped. Without the first rule PHX's own description came from its "Why use it" section.
  - `clean()` runs inside `describe`, before the cap, so a cut cannot leave half a secret unredacted. `show_main` decodes strictly, so the report catches `UnicodeDecodeError` as "no readable README".
  - Session IDs `NN-triage` fold into their phase and `probe` is not a phase, or they would be listed as phases.
  - `_cmd_report`'s "no recorded runs" exit now also requires no phase in the window, or a manual-only window would print nothing. A fully empty window still says no recorded runs; the prompt's "stays listed" applies when anything else is reported.
  - `--no-repos` drops the vault note's project links, since those need `CLAUDE.md` from a repo. This is the one difference from 12f behaviour, documented in the guide.
  - The scope line says `no run data` instead of `data through no data`.
- **Real-data check (read-only, aggregate):** 6 projects, 6 descriptions, read by hand, none missing; no warnings. Wide window: 101 phases (25 `phx`, 76 manual). A one-day window of manual work: 14 phases, 0 sessions, resource tables empty, `Cost` unknown. One project's 12 listed phases checked by hand against its plan, phase 00 and phases not started rightly left out. `--no-repos` text output was byte-identical to a real checkout of the pre-phase commit (f9c6bc6). Run time 0.5 s. Repos clean.
- **State root:** one early check, hashing `find` output, did not match its baseline and could not be reproduced. A repeat over `--all`, `--json`, `--markdown` and `--no-repos` matched on file hashes, sizes, mtimes and directory mtimes, nothing there was modified in the session (`find -mmin -30` empty), and a test covers it on synthetic data. The likely cause was the check itself, but that is unproven.
- **Follow-ups:** a phase with `phx` sessions only outside the window shows as `manual` if its span overlaps (the prompt's rule, documented in the guide). The ADR-0033 `phx status` and `run_end` overstatement remains open.
- **Tests:** 753 passed, 1 skipped (the opt-in redaction audit), 61 new in `tests/test_report_projects.py` over synthetic READMEs and a plan in `tests/fixtures/report/`. The hostile fixture's escapes and key are injected at test time. ruff, ruff format, mypy --strict and pre-commit clean.

### 2026-11-09 18:55 CST: Phase 12i: `phx run --only NN` (✅ Complete)
- **Timeline:** started 2026-11-09 18:48 CST (claim commit `174764f`) · finished 2026-11-09 18:55 CST · merged 2026-11-09 18:55 CST
- **Model:** Opus 5.5 (`claude-opus-5-5`), interactive, run from Nick's Lucent2 Phase 20k session.
- **Built:** `--only NN` on `phx run` and `phx resume` (`cli.py`, forwarded by `--detach`, exclusive with `--until`, `--max-phases`, `--pause-after`); `RunOptions.only`; `Supervisor._choose_only` (unknown → `only_unknown`, complete → `only_done`, deps → `only_deps`, open question → `blocked`, owner → `owner_gate`, `🔄` → the same resume as before via the new `_resume_in_progress`, `⛔` answered → resume, a pending usage-limit wait for NN is honoured); `_gate_after` ends the run with `--only NN done`, also for `review`; a pause recorded about another phase is carried through and restored (`pause_carried`); dry run honours it.
- **Acceptance:** `phx run --only 21 --dry-run --skip-test-check ~/Work/Lucent2` lists only 21 (Lucent2 has no 20o yet; 21 sits behind owner-gated 20l to 20n and the hand-run `🔄` 20k), while a plain dry run stops at 20k; `phx run --help` lists `--only NN`; all earlier tests pass unchanged.
- **Found:** the same dry run warns that Lucent2's shared-instructions test command (`export PATH=…`) cannot run without a shell, so a real Lucent2 build would fail verification until Lucent2 sets `test_command` in `.phx/config.toml`. Handed to Lucent2 Phase 20k.
- **Deviations:** none from the prompt. The refactor that extracted `_resume_in_progress` from `_choose` changes no behaviour.
- **Tests:** 790 passed, 1 skipped (was 780); ruff, ruff format and mypy clean. New: 6 supervisor tests, 5 CLI tests (help, three conflicts, `--detach` forwarding).
- **Files:** `src/phx/cli.py`, `src/phx/supervisor.py`, `tests/test_supervisor.py`, `tests/test_cli.py`, README, `docs/PHX_USER_GUIDE.md`, `docs/PHX_ARCHITECTURE.md`, `docs/PHX_SPECIFICATION.md` (R28), CHANGELOG, this plan.

### 2026-11-09 17:40 CST: Planning: phase 12i inserted (Planned)
- **Timeline:** started 2026-11-09 17:39 CST · finished 2026-11-09 17:40 CST
- **Request:** from the Lucent2 Phase 20k session (self-improvement). Lucent2 must have PHX build only the phase `/phase-add` just planned, but `phx run` takes the lowest eligible phase and ends at the first owner gate; Lucent2's 20l, 20m and 20n are eligible and owner-gated. Nick chose a PHX option over Lucent driving `/phase --auto` itself (Lucent2 ADR-0120).
- **Scope:** `--only NN` on `run`/`resume`, selection that ignores other phases, refusals, the run ending after the phase, exit codes, dry run, docs. Several named phases and contract changes are out.
- **Placement:** after 12h, the last phase; nothing is not started, so no dependents to rewire. Gate `auto`: code and tests only, no publication.
- **Model:** Opus 5.5 (Model rationale): supervisor selection, where a wrong pick runs the wrong phase unattended.
- **Decisions:** ADR-0036. Planned by hand in the Lucent2 session after a headless `claude -p "/phase-add …"` with bypassed permissions was refused by that session's safety classifier.
- **Files:** `prompts/PHX_phase-12i-run-only.md` (new), this plan (row, graph, model rationale, Last updated, this entry), `docs/PHX_DECISIONS.md` (ADR-0036, index row), vault note row and log line, timeline.

### 2026-11-05 06:26 CST: Planning: phase 12h inserted (Planned)
- **Timeline:** started 2026-11-05 06:24 CST · finished 2026-11-05 06:26 CST
- **Request:** Nick asked that a plain `phx report` always also do what `--vault` and `--svg` do (he wrote `--svc`), with the charts folder in a `charts<date time stamp>` format.
- **Scope:** saving by default, the stamped folder beside the note, embeds, `--no-save`, test isolation from the real vault, and correcting every "read-only" claim. Pruning old reports and a charts-location option are out.
- **Placement:** after 12g, which it extends; no phase is not started, so no dependents to rewire. Gate `review`: the phase writes a real note and Nick should see it.
- **Model:** Opus 5.5 (Model rationale): a new default that writes into the real vault, with no-overwrite and partial-failure rules.
- **Decisions:** ADR-0035, by Nick 2026-11-05 06:26 CST: save unless an output is chosen; folder beside the note with charts embedded; `--no-save` opt-out. Default left to the phase: folder name `charts2026-11-05-0624`, with no spaces, unlike the note.
- **Grounding notes:** tests that call `main(["report", ...])` with no output option would write to the real vault once saving is the default, so isolation comes first, in its own commit. `write_charts` overwrites, so the stamped folder needs its own reservation step.
- **Files:** `prompts/PHX_phase-12h-report-default-save.md` (new), this plan (row, graph, model rationale, Last updated, this entry), `docs/PHX_DECISIONS.md` (ADR-0035, index row), vault note row and log line, timeline.

### 2026-11-05 06:35 CST: Phase 12h: `phx report` saves a vault note and charts by default (✅ Complete)
- **Timeline:** started 2026-11-05 06:27 CST (claim commit 4f95358) · finished 2026-11-05 06:35 CST · merged 2026-11-05 06:35 CST
- **Model:** ran as claude-opus-5-5 (interactive session; plan lists Opus 5.5)
- **Built:** `render.save_report` and `reserve_chart_folder`, a `charts` argument on `to_markdown` and `write_vault` for a `## Charts` section, `--no-save`, and the default rule in `_cmd_report`. An autouse `_isolated_vault` fixture in `tests/conftest.py` landed first, in its own commit. Docs: user guide, README, architecture, threat model T22, spec R27, changelog, `report/__init__.py`.
- **Deviations:** none from ADR-0035. The prompt's `--no-save` conflict with `--vault` or `--svg` is an error, as specified; with `--json` or `--markdown` it does nothing.
- **Real check:** a real `phx report` wrote a note and `charts2026-11-05-0632`, stdout byte-identical to `--no-save`. All 4 embed targets exist and parse as XML; they were not opened in Obsidian itself. `--json` added nothing; `--by quarter` saved a pair, removed afterwards as check output. The 06:32 pair is kept as the first real output. State root unchanged by size and mtime.
- **Found, not touched:** one other project's main checkout has uncommitted edits dated 2026-11-04 07:05, before this phase. The report reads `main` through `git show`, so they did not affect it.
- **Follow-ups:** nothing prunes old notes and folders (out of scope, ADR-0035).
- **Tests:** 779 passed, 1 skipped (the opt-in redaction audit), 26 more than 12g. ruff, ruff format, mypy --strict and pre-commit clean.

### 2026-11-15 07:39 CST: Planning: phase 12j inserted (Planned)
- **Timeline:** started 2026-11-15 07:36 CST · finished 2026-11-15 07:39 CST
- **Request (Nick):** upgrade PHX, `/phase`, `/phase-add` and `/phased-project` so a project's root brainstorming document is captured in the timelines and other documentation, and adjust the Python timeline tool if needed. Quoted in the prompt.
- **Grounding:** the generator draws only hand-written `Planning:` entries; `src/phx/timeline.py` refuses to refresh with any untracked file (today `docs/PHX_NextSteps_Ideas.md` would block it); no skill template or command mentions a brainstorm. Real brainstorm documents exist in nunyo, OpenWebUI and project1111 with `**YYYY-MM-DD HH:MM**` entry headers (read for format only).
- **Scope:** generator, `phx` refresh, skill and templates, `/phase-add`, `/phase`, preflight, tests, docs, playbook. Rollout to other repos is a separate follow-up (several are in active planning).
- **Placement:** after 12i, the last phase; no phase is not started, so nothing to rewire. Gate `review`: Nick looks at a rendered SVG before merge and the phase changes his live skill.
- **Model:** Opus 5.5 (Model rationale). Planned and then built in the same interactive session at Nick's request.
- **Decisions:** ADR-0037. No owner question open; defaults (90-minute burst gap, commit the brainstorm with Phase 00 unless private) are in the prompt.
- **Files:** `prompts/PHX_phase-12j-brainstorm-capture.md` (new), this plan, `docs/PHX_DECISIONS.md` (ADR-0037), vault note row and log line.

### 2026-11-15 07:51 CST: Phase 12j: Brainstorm capture across the method, timeline and PHX (✅ Complete)
- **Timeline:** started 2026-11-15 07:39 CST (claim commit `4b42450`) · finished 2026-11-15 07:51 CST · merged 2026-11-15 07:51 CST
- **Model:** ran as claude-sonnet-5-5 interactively at Nick's request, in the session that planned it (plan lists Opus 5.5).
- **Built:** `phase_timeline.py` (skill copy and `scripts/` copy, byte-identical): `find_brainstorms`, `read_brainstorm`, `Builder.brainstorm_items` (bursts split at a 90-minute pause, suppressed by a hand-written brainstorm `Planning:` entry), `--brainstorm PATH`, table id `brainstorm`. `src/phx/timeline.py`: the clean check ignores untracked files and brainstorm paths. Skill: "Brainstorm documents" section, steps 2 and 3a, `BRAINSTORM` marker; templates: Brainstorm trace in the spec amendments, plan header line, Phase 00 bullet, vault section, prompt "Read first", shared-instructions lines; `/phase` and `/phase-add` (templates and this repo's copies); `prompts/PHX_preflight.md` item (i).
- **Acceptance:** a synthetic repo with a three-burst brainstorm draws bars in `--print`, the SVG and the table; a hand-written entry replaces them; an untracked brainstorm file no longer blocks `phx`'s refresh; all existing goldens unchanged. Read-only check on copies of real projects: OpenWebUI and project1111 (hand-written entries) draw as before; nunyo's and project1111's brainstorm files alone give 4 bursts. Nick approved the preview in-session (2026-11-15 07:51 CST).
- **Deviations:** no change to `src/phx/preflight.py` (the preflight change is prompt-only, so the supervisor parses nothing new); the `/phase` hands-off contract is untouched (`PHX-CONTRACT: 1`). Zoneless stamps take the offset of the nearest commit, which can be an hour off across a clock change; documented, and a zone after the time fixes it.
- **Follow-ups:** roll the new `phase.md`, `phase-add.md` and `phase_timeline.py` out to existing projects (MM3, CL, OCC, YTPL2, Lucent2) and adopt the trace in nunyo, OpenWebUI and project1111 when they are idle (a 12c-style phase; not planned yet). `docs/PHX_NextSteps_Ideas.md` (untracked, Nick's) was left alone.
- **Tests:** 798 passed, 1 skipped (was 790); ruff, ruff format and mypy clean. New: 7 generator tests, 1 refresh test (plus one corrected).
- **Files:** the skill's `SKILL.md`, `scripts/`, `templates/` (spec-amendments, IMPLEMENTATION_PLAN, vault-project-note, phase-prompt, phase-command, phase-add-command, _shared-instructions), `.claude/commands/phase.md` and `phase-add.md`, `prompts/PHX_shared-instructions.md`, `prompts/PHX_preflight.md`, `src/phx/timeline.py`, tests, README, `docs/PHX_GETTING_STARTED.md`, `PHX_USER_GUIDE.md`, `PHX_ARCHITECTURE.md`, `PHX_SPECIFICATION.md` (R29), CHANGELOG, this plan.

### 2026-11-26 13:35 CST: Planning: phase 12k inserted (Planned)
- **Timeline:** started 2026-11-26 13:32 CST · finished 2026-11-26 13:33 CST
- **Request (Nick, from a Lucent2 session):** port the guard just added to Lucent2's `phase_timeline.py` (`cd9b95b`) into PhaseHypervisor. Quoted in the prompt.
- **Grounding:** Lucent2's 20x close-out (`3d916f2`) rewrote 41 phases' finished/merged times; nothing in the generator could notice. PHX's two copies of the generator are identical and newer than Lucent2's (12j), so the function is ported, not the file.
- **Scope:** generator, tests, `SKILL.md`, two templates, this repo's `/phase` and shared instructions, playbook. Rollout to other repos is a follow-up.
- **Placement:** after 12j, the last phase; nothing to rewire. Gate `review`: it changes the live skill.
- **Model:** Opus 5.5 (Model rationale). Planned and built in the same interactive session at Nick's request.
- **Decisions:** ADR-0038. No owner question.
- **Files:** `prompts/PHX_phase-12k-timeline-rewrite-guard.md` (new), this plan, `docs/PHX_DECISIONS.md` (ADR-0038), vault note row and log line.

### 2026-11-26 13:42 CST: Phase 12k: Timeline guard against rewritten merged-phase times (✅ Complete)
- **Timeline:** started 2026-11-26 13:33 CST (claim commit `fd8c901`) · finished 2026-11-26 13:42 CST · merged 2026-11-26 13:42 CST
- **Model:** Opus 5.5 (`claude-opus-5-5`), as listed. Interactive; planned and built in one session at Nick's request.
- **Built:** `timeline_drift` with `_tl_times`, `_times_by_key` and `_mass_rewrites` in the skill's `phase_timeline.py` (copied byte-identically to `scripts/`), `EXIT_DRIFT = 3`, and the wiring in `main`: `--check` reports drift before staleness, and `--write` warns on stderr with its exit code unchanged. `phx.timeline.refresh` accepts exit 3, refreshes, and puts a `generator warning: merged phase times rewritten (…)` in its reason, which the supervisor logs. Docs: `SKILL.md` (Commands, `/phase status`, a "Rewritten history" paragraph), `templates/_shared-instructions.md`, `templates/phase-command.md`, this repo's `.claude/commands/phase.md` and `prompts/PHX_shared-instructions.md`, `docs/PHX_ARCHITECTURE.md`, CHANGELOG, playbook.
- **Deviations:** the claim-hash backticks are optional in the bullet pattern (the fixtures write `claim commit 1111111`); the same fix went into Lucent2's copy. `phx` refreshes on exit 3 instead of skipping, as ADR-0038 intends. No ADR change.
- **Acceptance:** against a detached copy of Lucent2 at `3d916f2`, `--check` exits 3 and names 41 phases. Against Lucent2's current `main` it exits 0. PHX's own `--check` exits 0.
- **Tests:** `uv run pytest` 804 passed, 1 skipped (6 new: two-phase commit flagged then cleared by a restore, single-phase fix ignored, uncommitted rewrite flagged, `(corrected` and unmerged bullets ignored, `--write` warns with exit 0, `phx` refresh warns). `ruff check`, `ruff format --check` and `mypy src` are clean; the byte-identical copy test passes.
- **Follow-ups:** roll the script into existing projects (MM3, CL, OCC, YTPL2, nunyo, OpenWebUI, project1111; Lucent2 has the guard but predates 12j's brainstorm capture). A one-phase rewrite of *another* phase's time is not caught (ADR-0038).
