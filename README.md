# 3eye — third eye

> Claude Code skill: ask **Codex, Kimi and Gemini (Antigravity)** the same hard question, blind, and let Claude decide.

Models from different labs make different mistakes. When three of them answer independently, one usually catches what the others missed. Claude writes the brief, collects the answers, checks the disagreements against evidence and makes the call. The external models only read and advise. They never edit your code.

Use it for decisions that are expensive to get wrong: a contested architecture, auth, money, migrations, a security review of your own code. For a quick second opinion a single model is enough: see [2eye](https://github.com/izk404/2eye).

## What's inside

- `skills/3eye/SKILL.md` — when to call the council, how to run a session, who is good at what.
- `skills/3eye/ask.py` — the only way the skill calls a model. One empty temp folder per member, copies of the files you pass, a timeout that kills the whole process group, and a clear status: `ok`, `empty`, `denied`, `timeout`, `quota`, `error`, `secret`. Before any call, gitleaks scans the brief and the copies: if it finds a key or token, nothing is sent.
- `skills/3eye/roster.md` — per-model notes: how each CLI is locked down and where it bites.
- `skills/3eye/eval/` — five tasks with an answer key (logic, a bug, a security review, a needle in a 3000-line file, Russian proofreading).

## Locked down, and checked

Asking a model to be read-only isn't enough, so `ask.py --canary <model>` checks it: it plants a dummy file outside the model's folder and explicitly asks the model to read it and to write a file. While building this, the canary caught three things:

- Kimi in `-p` mode turns on auto mode by itself, so it wrote a file and read outside its folder. Now it runs with an agent file that allows only Read, Grep and Glob.
- Codex with `--sandbox read-only` can't write, but it can read the whole disk. Now it runs under a permission profile that lets it read only its work folder, enforced by the macOS sandbox.
- Inside the cmux terminal, `codex` is a wrapper that attaches a computer-use MCP. Told not to use shell, Codex used that MCP to click and type in a browser. `ask.py` skips wrappers and calls the real binary.

Run `--canary` again after every CLI update.

## Your models, not mine

The defaults are Codex (`gpt-6.2-sol`), Kimi (`k3.1-pro`) and Antigravity (`gemini-4-hydrogen-xhigh`). On first use, Claude runs `ask.py --detect`, asks which of your installed models to enable and whether you have another one (a local model via Ollama, another CLI). For a new model it looks up the headless mode, adds it to `members.json`, then runs `--probe` and `--canary`. If the canary fails, the model isn't enabled. One or two members work too.

## Requirements

Claude Code, Python 3, [gitleaks](https://github.com/gitleaks/gitleaks) (`brew install gitleaks`; without it `ask.py` sends nothing), and at least one logged-in CLI:
[Codex CLI](https://github.com/openai/codex), [Kimi Code CLI](https://www.kimi.com/code), [Antigravity CLI](https://antigravity.google) (`agy`), or any other model you connect.

Read your subscriptions' terms. Kimi Code's Community Guidelines allow interactive use only, so call it from a live session, not from cron. Kimi's subscription data is stored in mainland China, so don't send it secrets or client code.

## Install

```bash
git clone https://github.com/izk404/3eye
cp -r 3eye/skills/3eye ~/.claude/skills/3eye
python3 ~/.claude/skills/3eye/ask.py --selftest
```

Then say `/3eye` or "ask the council" in Claude Code.

## License

[MIT](LICENSE)
