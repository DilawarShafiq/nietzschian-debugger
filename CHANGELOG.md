# Changelog

All notable changes to this project are documented here.

## [Unreleased]

### Added
- **OpenCode plugin — the Nietzsche agent.** OpenCode users can install the
  debugger as a plugin and select **Nietzsche** from `/agents` (or
  `Shift+Tab`). It runs on the model already configured in OpenCode, reads the
  repo, and never edits: the `edit` action and subagents are denied, and shell
  commands outside a read-only `git` allowlist ask first. Install with
  `opencode plugin add 'github:DilawarShafiq/nietzschian-debugger#main::path:plugins/opencode'`.

## [0.5.3] — 2026-11-25

### Added
- **Claude Code plugin — no API key needed.** The repo is now a Claude Code
  marketplace: `/plugin marketplace add DilawarShafiq/nietzschian-debugger`, then
  `/plugin install nietzschian@nietzschian-debugger`, and pick the *Nietzsche*
  output style. Runs on a Pro/Max/Team/Enterprise plan with no key. Output style
  contributed by Eluvade (#3).

### Fixed
- **OpenAI's newer models work.** The `openai` provider now sends
  `max_completion_tokens`; those models reject `max_tokens` with HTTP 400.
  OpenAI-compatible servers (Ollama, LM Studio, vLLM, …) keep `max_tokens`.
  Reported with a fix by Joanes-Iri (#7).
- **Error messages keep bracketed text.** `display_error` no longer reads the
  message as Rich markup, so `[providers]` in an install hint survives and a
  `[/tmp]` in an exception no longer crashes the error path (#7).
- The missing-`openai` hint now also shows the `uv tool` and `pipx` commands.

### Security
- **`predict` no longer passes your secrets to the code it runs.** API keys,
  tokens, passwords and other secret-looking variables are stripped from the
  child process's environment. The CLI and README now say plainly that `predict`
  is not a sandbox. Raised by bartvanderwal (#4).

## [0.5.2] — 2026-10-28

### Added
- **A Nietzschian spinner.** While a model thinks, it shows a different word each
  time — *"Revaluing…", "Gazing into the abyss…", "Tuning the fork…"* — instead of a
  flat "Thinking…". The wait is in character now (`predict` and `roast`).
- **"Choosing a local model" guidance in the README** — how to set up and switch
  models (hosted keys, Ollama install + `ollama pull`), plus which model suits which
  command: chat models for `roast`/`debug`, a *coding* model for `predict`.

### Fixed
- **`roast` is robust across model types.** A coding model asked to roast used to
  answer with a `predict`-style JSON/`DARE:` blob; the prompt now forbids structured
  output, and if a model still returns something structured or empty, it retries once
  firmer before falling back. Reasoning models' inline `<think>…</think>` is stripped
  everywhere (never shown, never spoils a `predict`).
- **Windows Unicode crash.** `predict` (running your code) and `debug --diff` (reading
  the git diff) decoded subprocess output as cp1252 on Windows and could crash with a
  `UnicodeDecodeError` on any emoji or accented text. Both now decode as UTF-8 with
  replacement, and `predict` runs the child in UTF-8 mode.

## [0.5.1] — 2026-10-28

### Fixed
- **Roast and predict output no longer leaks markdown.** Small local models spray
  `**bold**` markers that a terminal can't render; the output is now scrubbed to
  clean prose (dunder names like `__init__` are left intact). Roasts are also
  capped to their first two sentences, so a rambling model still lands in one or
  two lines as promised.

## [0.5.0] — 2026-10-28

### Added
- **`nietzschian predict <file>` — Proof of Understanding.** Dares you to predict
  what one of your functions returns, then *runs the code* for the truth (never a
  model guessing, which can be confidently wrong). Multiple rounds (`-n/--rounds`),
  then it names the *pattern* in your misses — not a score, a pattern.
- **`nietzschian roast <file>`** — one or two lines of Nietzschian contempt for a
  file. No session, no questions, no fix. "Not by wrath does one kill, but by
  laughter."

## [0.4.0] — 2026-10-28

### Added
- **Adaptive lenses (now the default).** Each turn it reads the developer's state
  and shifts between three methods with hysteresis — Nietzsche is home; it moves
  only on sustained or strong signals, not twitchily. The active lens shows in
  each turn header (`[Turn 3 · socrates]`):
  - **Socrates** — relentless clarification, for when you're *confused*.
  - **Nietzsche** — the tuning fork, for when you're *avoiding*.
  - **Zarathustra** — affirmation / amor-fati, for when you're *defeated*.
  None of them is soft — adaptivity changes the angle of the blade, never sheathes it.
- **`--lens <socrates|nietzsche|zarathustra>`** pins a single lens instead of
  adapting (`--intensity` / `-i` remain as aliases).

### Changed
- Corrected the Socrates and Zarathustra personas to the real philosophers:
  Socrates is relentless elenchus (not "gentle"); Zarathustra is affirmation
  (not "brutal").

## [0.3.0] — 2026-10-28

### Added
- **`nietzschian demo`** — a scripted session you can run with no API key, no cost.
- **`nietzschian share`** — export a finished session as clean, postable markdown.
- **`debug --diff`** — feed your uncommitted git changes as context, so it
  interrogates what you actually changed (`--since <ref>` to diff against a ref).
- **Multi-model support (`--model`)** — Claude by default; or OpenAI, Gemini,
  DeepSeek, Groq, Mistral, Together, OpenRouter, xAI, and local Ollama / LM Studio
  (no key, no cost), plus a `custom` endpoint for any OpenAI-compatible API.
  Install the extra with `pip install "nietzschian-debugger[providers]"`.

### Fixed
- Errors while generating the opening question now end the session cleanly
  instead of raising a raw traceback (affects every provider).

## [0.2.4] — 2026-10-28

### Fixed
- **Every error path crashed instead of showing its message.** `display_error`
  and `display_warning` passed `stderr=True` to Rich's `Console.print()`, which
  does not accept it — so an invalid API key, a rate limit, or any caught session
  error raised a `TypeError` traceback instead of the intended message. Errors now
  render through a stderr-configured console.

## [0.2.3] — 2026-10-27

### Changed
- **Exactly one question per turn is now enforced in code**, not just requested
  in the prompt. A response with more than one question is reprompted once; if it
  still over-asks, the model's own contextual response is kept — two real
  questions beat a canned non-sequitur.
- **No-answer enforcement hardened with a model-judge.** The cheap keyword check
  runs first; on turns that read like a diagnosis it escalates to a cheap model
  that judges whether the answer was handed over. A leak that can't be reprompted
  out falls back to a safe question — the one promise the tool makes is kept.

### UX
- The `[Turn N]` header now prints the instant you answer, before the (silent)
  generation — the pause reads as thinking, not a hang. No spinner by design.

## [0.2.2] — 2026-10-27

### Fixed
- **Windows crash at the "you solved it" screen.** The box-drawing characters
  (┣ ┗) in the Growth Profile and em-dashes in questions crashed with
  `UnicodeEncodeError` on cp1252 consoles (and whenever output was piped).
  Output is now forced to UTF-8 at startup, so it renders on every terminal.

## [0.2.1] — 2026-10-27

### Fixed
- `--version` reported `0.1.0` — now correctly reports the installed version.
- Removed the last "anti-AI" wording from the CLI (`--help`) and package docstring.
- Session errors are now surfaced to the developer instead of failing silently
  as "abandoned."

## [0.2.0] — 2026-10-27

The ground-up Python rewrite. The original `0.1.0` was a TypeScript/npm build;
this is the real tool, now on PyPI (`pip install nietzschian-debugger`).

### Added
- **"Tuning fork" Nietzsche persona** — it taps the assumption you're proudest
  of and listens for the one that rings hollow, instead of running a generic
  checklist. Grounded in *Twilight of the Idols* and the *Genealogy*.
- One worked example baked into the persona so the voice stays consistent.

### Changed
- **One question per turn** — no more menu of questions to dodge. It asks a
  single question you can't step around, then builds the next on your answer.
- Retired the "anti-AI" framing: it runs on Claude on purpose; it's
  anti-*outsourcing-your-thinking*. Every other tool hands you the answer —
  this one hands the question back.
- API-key setup help now shows PowerShell and CMD variants, not just bash.
- New public-domain banner (Curt Stoeving's portrait of Nietzsche).

### Fixed
- Questions were printed twice per turn (a multi-line response couldn't be
  cleared by a single-line escape). Now printed exactly once.

### Deprecated
- The npm package `nietzschian-debugger@0.1.0`. Use `pip install nietzschian-debugger`.

## [0.1.0] — 2026-02-25

- Initial release (TypeScript/npm): Debug Mode.

[0.2.0]: https://github.com/DilawarShafiq/nietzschian-debugger/releases/tag/v0.2.0
[0.1.0]: https://github.com/DilawarShafiq/nietzschian-debugger/releases/tag/v0.1.0
