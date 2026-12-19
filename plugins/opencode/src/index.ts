import { Agent, Plugin } from "@opencode/plugin"
import { NIETZSCHE_PROMPT } from "./prompt.js"

/** The agent ID shown by `/agents`, `--agent`, and `Shift+Tab`. */
export const AGENT_ID = "nietzsche"

/**
 * Read-only Git commands the agent may run without asking. Everything else in
 * the shell asks first; edits are denied outright.
 */
export const READ_ONLY_GIT_COMMANDS = [
  "git status*",
  "git diff*",
  "git log*",
  "git show*",
  "git grep*",
  "git rev-parse*",
  "git ls-files*",
  "git ls-tree*",
  "git cat-file*",
  "git blame*",
] as const

const permissions = [
  { action: "edit", resource: "*", effect: "deny" },
  { action: "subagent", resource: "*", effect: "deny" },
  ...READ_ONLY_GIT_COMMANDS.map((resource) => ({
    action: "shell",
    resource,
    effect: "allow" as const,
  })),
  { action: "shell", resource: "*", effect: "ask" },
] satisfies Agent.Info["permissions"]

/**
 * The OpenCode plugin registers the debugger's voice as a primary agent.
 * Choosing the agent is the OpenCode equivalent of switching to the Nietzsche
 * output style in Claude Code.
 */
export default Plugin.define({
  id: "nietzschian.debugger",
  async setup(ctx) {
    await ctx.agent.transform((editor) => {
      editor.update(AGENT_ID, (agent) => {
        agent.name = Agent.Name.make("Nietzsche")
        agent.description =
          "The debugger that hands the question back: exactly one question per turn, never the fix."
        agent.mode = "primary"
        agent.system = NIETZSCHE_PROMPT
        agent.permissions = permissions.map((rule) => ({ ...rule }))
      })
    })
  },
})
