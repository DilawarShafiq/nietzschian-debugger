# Nietzschian Debugger — OpenCode plugin

The debugger's voice as an OpenCode agent. It asks exactly one question per
turn, never hands over the fix, and reads your repo so its questions point at
real lines.

This is the OpenCode counterpart of the Claude Code output style in
[`plugins/nietzschian`](../nietzschian). It runs on the model and account you
already use in OpenCode — no extra API key.

## Install

Requires **OpenCode V2** (`opencode --version` reports 2.x).

Install the plugin from this repository with the OpenCode CLI:

```bash
opencode plugin add 'github:DilawarShafiq/nietzschian-debugger#main::path:plugins/opencode'
```

Or add the plugin directory to your global or project `opencode.json(c)`:

```jsonc
{
  "$schema": "https://opencode.ai/config.json",
  "plugins": ["/absolute/path/to/nietzschian-debugger/plugins/opencode"]
}
```

Changes to `opencode.json(c)` reload automatically; no restart is needed.

## Use

In OpenCode, choose the **Nietzsche** agent from `/agents` (or press
**Shift+Tab** to cycle agents), then describe your bug. Back to normal: select
another agent such as **Build** the same way.

```text
My login endpoint returns 500, but only for accounts created before last week.
```

The agent can read files, search the code, inspect `git diff` / `git log`, and
run read-only Git commands. It cannot edit, write, or create files: the plugin
denies the `edit` action and disables subagents, so a child agent cannot edit
either. Shell commands outside a small read-only `git` allowlist ask for
approval first. Web fetches and the other read-only tools stay available.

The Claude Code output style and the OpenCode agent share the same prompt
(`plugins/nietzschian/output-styles/nietzsche.md` and
`src/prompt.ts`). The CLI still adds the enforced validator, quote corpus,
sessions, growth scoring, `predict`, and `roast`; this plugin is the voice.

## Plugin details

| | |
| --- | --- |
| Plugin ID | `nietzschian.debugger` |
| Agent ID | `nietzsche` |
| Agent name | Nietzsche |
| Agent mode | `primary` |
| Permissions | edit denied, subagents denied, read-only Git allowed, other shell asks |

## Development

Type-check the plugin (OpenCode loads the TypeScript source directly, so there
is no build step):

```bash
cd plugins/opencode
npm install --no-package-lock
npx tsc --noEmit --strict --skipLibCheck --module NodeNext --moduleResolution NodeNext --target ES2022 src/index.ts src/prompt.ts
```

Verify the agent registers with your local OpenCode:

```bash
opencode debug agents --standalone | grep -A5 '"id": "nietzsche"'
```
