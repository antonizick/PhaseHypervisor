# PHX Phase 12k: Timeline guard against rewritten merged-phase times

**Model:** Opus 5.5 (`/model claude-opus-5-5`) · **Depends on:** 12j · **Branch:** `phase-12k-timeline-rewrite-guard` · **Worktree:** `../PhaseHypervisor-phase-12k` · **Gate:** review

On 2026-11-26 Lucent2's Phase 20x close-out (commit `3d916f2` in `~/Work/Lucent2`) rewrote the `finished` and `merged` times of 41 earlier phases' Timeline bullets to its own close-out time, apparently a replace-all meant for its own line. The generator drew the damage faithfully: every phase from 18 to 27b became a 20-day bar in one session, and active time read 524 days instead of 5. `--check` said nothing, because it only compares the outputs with the inputs. Lucent2 repaired the bullets (`e128095`) and added a guard to its own copy of `phase_timeline.py` (`cd9b95b`). This phase ports that guard into the skill's generator, so every project gets it, and documents it in the method.

## Read first
`CLAUDE.md`, `prompts/PHX_shared-instructions.md`, **ADR-0038** (this phase's decisions), ADR-0025 to ADR-0027 and ADR-0030 (timeline), ADR-0037 (12j, the newest generator change), the skill's `SKILL.md` "Visual timeline", and the reference implementation: `git -C ~/Work/Lucent2 show cd9b95b` (function `timeline_drift` and its helpers in `scripts/phase_timeline.py`; Lucent2's copy predates 12j, so port the function, never the file).

## Nick's request (verbatim intent, 2026-11-26 13:32 CST)
After the Lucent2 timeline was repaired: "yes, add that check" (a check in `phase_timeline.py --check` that flags a finish time changed after its phase was merged), then "yes, port it to PhaseHypervisor".

## Decisions already made (ADR-0038)
- **What is flagged:** one change, a commit to the plan or the uncommitted plan against `HEAD`, that alters the `finished`/`merged` times of **more than one** already-merged Timeline bullet, for as long as a bullet it rewrote still carries the rewritten value. A single-phase edit (a merge-minute fix, a re-close) is never flagged. A rule that freezes the first merged value was tried in Lucent2 and rejected: it flagged three legitimate edits.
- **Repair:** a later change back to a value the bullet held before clears the flag. **Escape:** `(corrected <TS>: <why>)` in a bullet allows a deliberate fix.
- **Identity:** a bullet is matched by its unique `started|reopened <TS> (claim commit `<hash>`)` prefix; bullets without a claim hash are ignored.
- **Exit code 3** for `--check` (1 stays "stale", 2 stays usage); `--check` reports drift before staleness. `--write` prints the same warning to stderr and keeps its exit code, so `phx`'s refresh is not broken by it.
- **Cost:** one `git log --reverse -p -U0 -- <plan>` per run (about 0.5 s on Lucent2's 400-commit plan); standard library only.

## Goal
On any phased repo, `python3 scripts/phase_timeline.py --check` exits 3 and names each phase, the commit and the old and new times when a mass rewrite of merged times is present, and exits as before otherwise. `/phase status` reports it, and the method tells agents never to search-and-replace timestamps across the Phase Log.

## What exists (verified 2026-11-26 13:32 CST; re-check before relying on it)
- `plugins/phased-project/skills/phased-project/scripts/phase_timeline.py` (1755 lines) is byte-identical to `scripts/phase_timeline.py` (`tests/test_phase_timeline.py` asserts it). `EXIT_STALE = 1`, `EXIT_USAGE = 2`; `main` compares wanted outputs with files and returns `EXIT_STALE`. `locate_plan(repo)` finds the plan.
- Lucent2's `cd9b95b`: `_TL_BULLET`, `_TL_TIMES`, `_PHASE_HEADING`, `_tl_times`, `_times_by_key`, `_mass_rewrites`, `timeline_drift`, the `main` wiring and `EXIT_DRIFT = 3`. Tested there against the damaging commit (exit 3, 41 phases), the repaired `main` (0), an uncommitted 7-phase rewrite (3), a one-phase fix (not flagged) and `(corrected` (not flagged).
- `tests/test_phase_timeline.py` (31 tests) builds temp repos with git; `tests/fixtures/timeline/` holds plans and goldens.
- Docs that describe `--check`: `SKILL.md` (Commands line ~227 and the `/phase status` line ~234), `templates/_shared-instructions.md` (~line 74), `templates/phase-command.md` (`status` step), this repo's `.claude/commands/phase.md` and `prompts/PHX_shared-instructions.md`, the playbook `/home/nick/Documents/04 Resources/Claude Code Phased Project Method.md` (~line 208).
- `src/phx/timeline.py` runs `--write` during a run; it must keep working with a warning on stderr.

## Tasks
1. **Generator:** port `timeline_drift` and helpers into the skill's `phase_timeline.py`, wire it into `main` (exit 3 on `--check`, warning on `--write`), update the module docstring and `--check` help; copy byte-identically to `scripts/`.
2. **Tests** (temp git repos, no network): a commit rewriting two merged bullets gives exit 3 and names both phases and the commit; one-phase rewrite is not flagged; an uncommitted mass rewrite is flagged as "the uncommitted plan"; a later commit restoring the values clears it; `(corrected` clears it; a bullet still "not merged yet" is ignored; `--write` still exits 0 and prints the warning; existing goldens unchanged.
3. **Method docs:** `SKILL.md`, both templates, this repo's `/phase` and shared instructions: the exit code, what it means, "never search-and-replace a timestamp across the Phase Log", how to restore, the `(corrected` escape. Playbook note likewise.
4. **phx:** confirm `src/phx/timeline.py` treats exit 3 from `--check` (if it calls it) sensibly; no behaviour change needed for `--write`.

## Out of scope
Rolling the new script into existing projects (MM3, CL, OCC, YTPL2, nunyo, OpenWebUI, project1111, Lucent2's 12j catch-up): a follow-up like 12c.

## Tests
`uv run pytest`, `uv run ruff check .`, `uv run ruff format --check .`, `uv run mypy src` clean; the byte-identical copy test passes.

## Acceptance criteria
- Against a copy of Lucent2 at `3d916f2`, the new script's `--check` exits 3 naming 41 phases; against Lucent2's current `main` it exits 0 or 1, never 3.
- PHX's own `--check` on `main` does not exit 3.

## Phase-specific docs
CHANGELOG, `SKILL.md`, templates, playbook, ADR-0038 (as built if anything changes), vault note. Then the standard close-out checklist.
