# SearchLabScouts

Self-evolving, polyglot edge-to-cloud AI orchestration framework built for constrained Android (Termux) clients paired with remote flagship LLM hosts.

## Architecture
- **`sparks/`**: Concurrent polyglot micro-probes (`Bash`, `Python`, `Node.js`) gathering real-time RAM, CPU load, battery/Wi-Fi state, network latency, and ledger metrics.
- **`scout_runner.py`**: Dispatches all Sparks in parallel, injects live telemetry + `SKILL.md` into remote inference, and triggers post-run evolution.
- **`oracle.py`**: Rewrites `SKILL.md` based on empirical run outcomes, advances mastery tiers (`Apprentice` -> `Associate` -> `Journeyman` -> `Master`), logs SHA-256 hash-chained Continuing Education (CE) time, and commits diffs to Git.
- **`ce_exam.py` & `status.py`**: Generates practical mastery exams from real logged sessions and audits cryptographic ledger integrity.

## Automated Diagnostics & Sentinel Modules
- **`mend.py <script>`**: Runs a failing script, captures its `stderr` traceback, backs it up, and rewrites the broken source via the `heavy` MoE tier.
- **`err_hook.sh` (`wtf` & `auto_oracle`)**: Hooks into `~/.bashrc` to diagnose failed shell commands alongside referenced local scripts.
- **`dissonance_daemon.py` & `tui_watch`**: Tails interactive TUI CLI sessions (`gemini`, `codex`), detects argumentative/rebuttal friction in plaintext user inputs, saves preceding/following context windows to `ledger/dissonance_incidents/`, and fires an Android push notification via `termux-notification`.
