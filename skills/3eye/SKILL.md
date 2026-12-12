---
name: 3eye
description: >
  "Third eye" (3eye) — a council of external models from different labs: Codex
  (OpenAI GPT), Kimi (Moonshot), Antigravity (Google Gemini). Claude chairs and is
  the only one who accepts results. Turn on when the user invokes /3eye or says
  "third eye", "council of models", "ask all the models", and on serious tasks with
  several defensible solutions: contested architecture, a large irreversible
  decision (money, auth, migrations, production), a security review of your own
  code, being stuck after a single second opinion did not help. Do NOT turn on for
  simple tasks (one second opinion is enough), for taste/UI/prose (Claude's
  strength), or for mechanical edits. Read-only: external models never edit code.
---

# 3eye — a council of external models

## What it is
Models from different labs make uncorrelated mistakes. Three independent opinions gathered blind
catch what a single model (Claude included) would miss.

**Golden rule: the models advise, Claude decides and accepts. Majority agreement is not proof.**

## Members (details and traps — `roster.md`)
| Member | Model | Tier |
|---|---|---|
| `codex` | gpt-6.2-sol, high | OpenAI mid tier |
| `codex-deep` | gpt-6.2-astra, high | flagship; only when the user asks to "go deep" or for the deciding question of something irreversible; one call |
| `kimi` | k3.1-pro | Kimi flagship (Moonshot has no mid tier) |
| `agy` | gemini-4-hydrogen-xhigh | Gemini 4 entry model, available on every Antigravity plan |

Members and models are chosen per user in `members.json` (see "First run"). Built-in defaults are in `MODELS` at the top of `ask.py`.

## Who is stronger at what
From a small eval (`eval/`, 5 tasks with an answer key) and public benchmarks (`roster.md`).
On logic, bug finding, Russian proofreading and a security review all three answered correctly.
The eval is small: the differences are in speed, coverage and reliability, not correctness.

| Task | Call | Why |
|---|---|---|
| Architecture, contested decision, logic | all three (council) | all were correct; the value is independence |
| Security review of your own code | `codex` + `agy`, `kimi` third | codex and agy ranked RCE first; agy had the widest coverage; nobody refused |
| Large files, logs, search through volume | `kimi`, `codex` | **not `agy`**: failed to find a duplicate in a 3000-line file within 10 minutes |
| "Miss nothing": edge cases, completeness | `agy` | widest coverage; check its extra suggestions, some are over-corrections |
| Terminal / agentic tasks, long context | `kimi` | top of Terminal-Bench 4.0, 1M context |
| Short precise verdict, calculation, auth/money | `codex` | concise and exact; `codex-deep` for the deciding call |
| Prose, UI, taste | Claude itself | external models found nothing Claude would not |

One member is enough → "expert" mode; high cost of error → council.

## First run: choose the members
If there is no `members.json` next to `ask.py`, set it up before the first session:
1. `python3 ~/.claude/skills/3eye/ask.py --detect` — which model CLIs are installed. `gitleaks` must be installed too (`brew install gitleaks`): without it `ask.py` sends nothing.
2. Ask the user (AskUserQuestion, multi-select): which detected models to enable. A second question: "Do you have another model to connect?" — no / a local model (Ollama, LM Studio, `llm`) / another subscription CLI.
3. For every model to enable: `ask.py --probe <member>` (answers at all) and `ask.py --canary <member>` (must not read outside its folder or write). **Canary FAIL → do not enable it**, tell the user why.
4. Write `members.json` (see `members.example.json`): `enabled`, optional `models` overrides, `custom` members. If the user only has one or two members, 3eye still works; one member is just a second opinion.

## Connecting another model
1. Find its CLI and read its docs (Context7 or the official site) for: a non-interactive "one prompt in, answer out" mode; a read-only / plan / sandbox mode; machine-readable output.
2. Add it to `custom` in `members.json`:
   - `cmd`: the command as a list; `"{prompt}"` is replaced by the prompt, or set `"input": "stdin"`.
   - `inline_files: true` for models without tools (e.g. `ollama run`, `llm`): file contents go into the prompt.
   - A CLI agent with tools must be run in its read-only mode. Never with flags that skip permissions.
3. `--probe` and `--canary` must both PASS. Then add a section to `roster.md` and a row "unknown — run the eval" to the routing table; `eval/run.sh` (with the member added) tells you what it is good at.
4. Do not add Claude-family models: the point is a different lab with uncorrelated mistakes.

## Modes
1. **Council** — one question to 2–3 members in parallel, blind.
2. **Expert** — one question to the strongest member for the task.
There is no write mode (a member editing code in a worktree). Do not improvise one by hand.

## Reviewing a change (diff)
Every member must review the same bytes. Build one package, never paste a diff into the brief by hand:
```bash
python3 ~/.claude/skills/3eye/ask.py --diff <repo> <base> $D/review
# base=HEAD → uncommitted changes only; base=main → the branch since it left main + uncommitted
```
- It writes `change.patch` (committed, staged, unstaged and untracked changes, deleted files included) and `files/` (current versions of the changed files, for context). A git error or an empty diff stops it: "nothing to review" is never a silent pass.
- Pass both: `--files $D/review/change.patch $D/review/files`. The brief says: review the change in `change.patch`; `files/` holds the changed files for context; use the findings format.
- The package goes through the same secret scan. Third-party or client code → the user's explicit yes first (see Safety).
- Reviews run long: a 25-line patch took Codex 525 s (the first try hit the 7-minute default). Call with `--timeout 600`.
- Large patch (thousands of lines) → not to `agy`; split it by directory or ask `kimi`/`codex`.
- Make one member blind (step 2): no PR description, no "by design".

## Running a session
1. **Acceptance criteria and your own answer before the call.** Write down what will count as a correct answer and how you will check it, and next to it your own short decision. Write it before reading any answer, so the synthesis can show whether the council changed your mind or you followed the majority.
2. **A self-contained brief file.** The models do not see the conversation. Template:
   ```
   Task: <one sentence>
   Context: <what matters; listed files are in the folder>
   Constraints: <what must not be proposed>
   Required: your solution; one alternative; the condition under which your conclusion is wrong.
   Format: <answer structure and language>
   ```
   - **Findings format (reviews, bug hunts, security).** Paste this as the Format line, so three answers merge by `where` instead of by reading. A field list, not JSON: Kimi and Gemini break strict JSON.
     ```
     Findings, most severe first. For each finding exactly these fields:
     - severity: critical | high | medium | low
     - confidence: high | medium | low
     - where: file:line (or section)
     - evidence: a quote from the files and a concrete input or scenario that shows it
     - impact: what goes wrong for whom
     - fix: the smallest change
     Only findings you can show from the files; no style nitpicks. None → write exactly: NO CONFIRMED FINDINGS
     Last line: VERDICT: APPROVE | REVISE | BLOCK
     ```
   - **Blind member (code or plan review).** One member gets only the material and the task: no "by design", "out of scope" or explanation of intent. The others get the full brief. A blind reviewer finds bugs the brief has already excused.
   - **Devil's advocate (optional).** If the user or you already lean towards an option, one member is told to find the strongest case against it (leaning against → the case for it). Mark this in the synthesis: the position was assigned, not reached. By default every member is neutral. Put these rules into that member's brief, or it invents objections:
     ```
     Role (assigned): make the strongest case AGAINST <option>.
     - Every argument needs evidence: a concrete input, a scenario, a quote from the files, a number.
     - Do not invent objections or oppose what is genuinely sound. If the option holds, say so.
       The role changes how you present, not whether you acknowledge facts.
     - Severity in proportion: a cosmetic point is not a blocker.
     ```
3. **Material only as copies via `--files`.** No absolute paths to the repository in the brief.
4. **Call** (each member as a separate process, in parallel):
   ```bash
   A=~/.claude/skills/3eye/ask.py; D=<session folder in a temp dir>
   python3 $A codex brief.md $D --files <files> &
   python3 $A kimi  brief.md $D --files <files> &
   python3 $A agy   brief.md $D --files <files> &
   wait
   ```
   Answers in `$D/<member>.md`, status in `$D/<member>.json`, raw output in `$D/<member>.raw`.
   Every later call (challenge, round 2) gets its own folder (`$D/challenge-1`, `$D/round-2`): a second call into the same folder overwrites the member's answer. The work folder is deleted after each call, so pass `--files` again every time.
5. **Statuses:** `ok`; `empty` (already retried once); `denied` (agy wanted a permission — rephrase the brief so no shell is needed); `timeout`; `quota`; `error` (see `.raw`); `secret` (gitleaks found a secret in the brief or `--files`, nothing was sent; `secrets` in `.json` lists file, rule, line — remove the secret or the file and call again).
6. **Challenge (optional).** You doubt a member's finding → a new brief to that same member, with the same `--files`, into a new folder: its previous answer, your counter-argument with evidence, and "defend it with a quote from the files and a concrete input, downgrade it, or retract it". At most once per finding. Unlike round 2, this goes to one member about one finding, not anonymised to everyone.
   Judging the reply: a defence counts only if you re-open the quoted place and it holds. A retraction without a new argument is a weak signal, not a verdict: models give in to a confident rebuttal most of the time, even a wrong one. Settle it with evidence; a finding you dismiss goes into the synthesis as "dismissed, because…".
7. **Synthesis** (Claude does this, not the models): agreement → still verify; disagreement → settle it with evidence (a test, a document, a calculation) or leave it explicitly open; a unique finding by one member → verify it separately. With the findings format, merge by `where`: one line per place, who found it, the highest severity, and your verdict after checking the evidence. Report to the user: the result, who said what in brief, what was verified, what remains open, any assigned position, and one line: "my answer before the council was X; changed / kept it because…".
8. **Optional round 2** — anonymised answers ("Model 1/2/3") to everyone for cross-critique. At most one extra round.

## Degradation
- 3 answers — full council; 2 — fine; 1 — say "incomplete council"; 0 — decide alone and say so.
- `quota` for a member — do not retry, continue without it.
- Budget: ≤3 members × ≤2 rounds, 7-minute timeout per call (the `ask.py` default).

## Safety
- **Never send secrets.** Keys, tokens, `.env` files, password stores go neither into the brief nor into `--files`. `ask.py` enforces it: gitleaks scans the brief and the copies before any call, with its own config, so the material cannot switch the scan off (an inline `gitleaks:allow`, a `.gitleaks.toml` in the files, a key inside an archive are all caught); no gitleaks → it stops. `--allow-unscanned` skips only a missing gitleaks; Claude never adds it on its own, only on the user's explicit say for that call.
- **Third-party or client code, personal data** — only after the user's explicit yes for that exact set of files: these are three external companies.
- **Kimi stores subscription data in mainland China and trains on conversations by default.** Sessions with sensitive material run without Kimi (codex + agy).
- **Kimi only in a live session at the user's request.** Kimi Code's Community Guidelines limit the subscription to interactive use and forbid scripted batch execution: no cron jobs, no loops over many tasks.
- Every member works in its own empty temp folder with copies. The locks were verified with a canary (`roster.md`). Never use flags that remove them (`--dangerously-skip-permissions`, `--yolo`, `--auto`).
- Security tasks: the same boundaries for every model — your own infrastructure, CTFs, lab environments. Pick the model by quality, not by who refuses less.

## Health checks
- `python3 ~/.claude/skills/3eye/ask.py --selftest` — status logic, custom members, canary logic, secret scan; no model calls. Requires gitleaks.
- `ask.py --probe <member>`, `ask.py --canary <member>` — one member, real calls.
- `eval/run.sh` — 5 tasks × 3 members (spends quota; run it manually); the key is in `eval/KEY.md`.
- A model or CLI changed → rerun the canary from `roster.md` and `eval/run.sh`, update the table.

## Log
After a session, one line in `eval/ledger.md`: date · mode · task type · who failed/refused · who was right after verification. Change the routing only after an eval or a clear failure.
