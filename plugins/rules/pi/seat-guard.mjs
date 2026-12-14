/** seat_guard: the platform's guard for a Pi session: a seat, a worker or the owner's own Pi.
 *
 *  Claude Code runs hooks/pre-tool-use-guard.sh before every shell command; Pi has no hooks, so
 *  without this a Pi session could push to a protected branch, rewrite history, merge into the
 *  base or restart a service. Every call of a shell tool (`bash`, `powershell`) is shown to the same
 *  script with the same input shape, and refused when it refuses. A call that a script of the
 *  `codemode` tool makes is a tool call too. If the script cannot run, the command is refused:
 *  a guard that fails open is no guard. A `!` command is the user's own command, not a tool call,
 *  and does not come here. A seat loads the extension from its own Pi agent folder, which
 *  `dev-workspace add-worker pi` and the loop write before the seat starts. The owner's Pi loads
 *  it from the `extensions` list of ~/.pi/agent/settings.json, which `ai-guardrails install` keeps. */
import { spawnSync } from "node:child_process";
import { fileURLToPath } from "node:url";

export const GUARD = fileURLToPath(new URL("../hooks/pre-tool-use-guard.sh", import.meta.url));
/** The built-in tools of Pi that run a shell command (checked against Pi 1.5.0). */
export const SHELL_TOOLS = new Set(["bash", "powershell"]);

/** {block, reason} for a refused command, null for an allowed one. */
export function check(command, cwd, guard = GUARD) {
  const input = JSON.stringify({ tool_name: "Bash", tool_input: { command }, cwd });
  const result = spawnSync("bash", [guard], { input, encoding: "utf8", timeout: 20000 });
  if (result.status === 0) return null;
  if (result.status === 2) {
    return { block: true, reason: (result.stderr || "refused by the platform guard").trim() };
  }
  return { block: true, reason: "the platform guard could not run, so this command is refused" };
}

export default function seatGuard(pi) {
  pi.on("tool_call", async (event, ctx) => {
    if (!SHELL_TOOLS.has(event.toolName)) return undefined;
    return check(String(event.input?.command ?? ""), ctx?.cwd ?? process.cwd()) ?? undefined;
  });
}
