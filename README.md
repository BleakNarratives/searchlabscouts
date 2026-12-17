# SearchLabScouts

Self-evolving, polyglot edge-to-cloud AI orchestration framework built for constrained Android (Termux) clients paired with remote flagship LLM hosts.

## Command-line interface
Run `./searchlabscouts --help` from the repository directory to see available commands:

```sh
./searchlabscouts run "Your task prompt"
./searchlabscouts status
./searchlabscouts exam
./searchlabscouts models
./searchlabscouts mend path/to/script.py
./searchlabscouts harvest path/to/credentials.env
./searchlabscouts import-secrets path/to/keys.txt
```

The CLI uses only the Python standard library and delegates to the existing scripts. `import-secrets` without a file reads the Termux clipboard (or standard input where unavailable). To make the command available globally, symlink the launcher into a directory on your `PATH`:

```sh
mkdir -p "$HOME/.local/bin"
ln -sf "$(pwd)/searchlabscouts" "$HOME/.local/bin/searchlabscouts"
export PATH="$HOME/.local/bin:$PATH"
```

## Architecture
- **`sparks/`**: Concurrent polyglot micro-probes (`Bash`, `Python`, `Node.js`) gathering real-time RAM, CPU load, battery/Wi-Fi state, network latency, and ledger metrics.
- **`scout_runner.py`**: Dispatches all Sparks in parallel, injects live telemetry + `SKILL.md` into remote inference, and triggers post-run evolution.
- **`oracle.py`**: Rewrites `SKILL.md` based on empirical run outcomes, advances mastery tiers (`Apprentice` -> `Associate` -> `Journeyman` -> `Master`), and logs a SHA-256 hash-chained local ledger. Prompts are represented by hashes; auto-committing `SKILL.md` is disabled unless `ORACLE_AUTO_COMMIT=1`.
- **`ce_exam.py` & `status.py`**: Generates practical mastery exams from real logged sessions and audits cryptographic ledger integrity.

## Automated Diagnostics & Sentinel Modules
- **`mend.py <script>`**: Offers an interactive, reviewed patch for a failing script via the `heavy` MoE tier; it does not overwrite files without explicit approval.
- **`err_hook.sh` (`wtf` & `auto_oracle`)**: Hooks into `~/.bashrc` to diagnose failed shell commands alongside referenced local scripts.
- **`dissonance_daemon.py` & `tui_watch`**: Optionally detects session friction in `gemini`/`codex` terminal output. Capture is off by default; explicitly set `SEARCHLABSCOUTS_ENABLE_SESSION_CAPTURE=1` to enable it. Captured logs and incidents are redacted where recognizable and stored with owner-only permissions; notifications do not include captured text.

## Credential handling
- The credential import tools no longer scan home-directory dotfiles automatically. `harvest_local_secrets.py` checks environment variables and only scans file paths explicitly passed on the command line.
- To scan a specific file, pass its path explicitly, for example `./harvest_local_secrets.py ~/.config/provider/credentials.env`. Review the target file first.
- `~/.concierge/vault.json` remains plaintext JSON protected by owner-only permissions (directory `0700`, file and backups `0600`). Use full-disk encryption and do not sync or commit this file; this is not encryption at rest.
- Remote provider endpoints must use HTTPS. HTTP is accepted only for loopback hosts; authenticated requests do not follow redirects.
