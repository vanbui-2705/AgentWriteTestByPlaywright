# SDD ledger — plan: docs/superpowers/plans/2026-12-16-testing-agent.md
Pre-flight: Task 1 only this session (user request); later tasks unchanged.
Task 1: Ruling: bot repo created locally with git init at E:\MVS\sb-test-agent, not on GitHub — user said phase A needs no push; GitHub creation is outward-facing — cost if wrong: one gh repo create + push later.
Task 1: Ruling: .claude/README.md and .claude/TASKS.md not copied — not in plan Files list — cost if wrong: copy two files later.
Task 1: Ruling: docs (architecture, overview, plan) moved into bot repo docs/, orchestrator-plan.md deleted — user request — none.
Task 1: Ruling: SecurityBox-Center-MODULES.md copied from sb-cyber-test/reports-md/ (not at repo root; CLAUDE.md @-includes it from root) into agent-config/ root — keeps CLAUDE.md include working — cost if wrong: stale module list, recopy.
Task 1: Ruling: test uses ROOT relative to test file instead of Path('agent-config') — cwd-independent — none.
Task 1: Ruling: step 1 GitHub repo creation deferred to phase B — local git init only — see first ruling.
Task 1: complete (commits edb413c..8d5345d, tests: python -m pytest -q → 2 passed in 0.03s)
Task 6: Ruling: executed Task 6 before Tasks 2-5 (user asked for agent tasks only) — run_agent reads only mode/run_id from task.json, so no dependency on prepare — cost if wrong: adjust build_prompt when prepare lands.
Task 6: Ruling: work on branch feat/testing-agent, not main — skill forbids implementing on main without consent — none.
Task 6: Ruling: agent_runner/config.py + tests/test_config.py (Task 3 step 3) pulled forward — run_agent CLI must read env via config.py per Global Constraints — cost if wrong: Task 3 must skip its config part.
Task 6: Ruling: run_agent.main takes optional env mapping (default os.environ) — testable without monkeypatching os.environ — none.
Task 6: Ruling: extra tests added beyond brief (main success/timeout/bad_output, settings permissions, testing-agent frontmatter) — cover session.json contract — none.
Task 6: Ruling: Step 6 (manual real run on runner) deferred — needs AGENT_HOME, claude-config, sheet and prepare (Tasks 2-4) — cost if wrong: agent prompt untested end-to-end until then.
Task 6: Ruling: trace.py synced to e:/MVS/sb-cyber-test/.claude/hooks/trace.py (untracked in that repo) — plan step 5 — none.
Task 6: complete (commits 8d5345d..9b05d24, tests: e:/MVS/sb-cyber-test/.venv/Scripts/python.exe -m pytest -q → 16 passed in 0.05s)
Final review: self-review (no subagent tool use allowed without user request)
Final: fixed claude.cmd not found by subprocess on Windows (npm install) — test_run_claude_resolves_cmd_shim RED→GREEN, suite 17/17
Final: Ruling: testing-agent step 6 asked test-writer to delete files, but no agent has delete permission — changed to keep files, outcome skipped, reason "test vẫn fail: …", files listed for reviewer — cost if wrong: failing test file may reach draft PR; reviewer must drop it.
Final: minor (deferred): run_agent.main raises if task.json missing (no session.json written) — Task 9 only calls it when has_work=true.
Final: minor (deferred): prompt passes through cmd.exe via claude.cmd; safe today (no & | < > ^ % in prompt), revisit if prompt gains such chars.
