// Offline check of the Pi guard extension, with a stub of the Pi interface and a stub of the guard script:
// a command that the guard refuses does not run and gets the reason of the guard, a permitted command runs,
// each shell tool comes to the guard, each other tool does not, and a guard that cannot run refuses the command.
// Run: node pi/check-command-guard.mjs
import assert from "node:assert/strict";
import fs from "node:fs";
import os from "node:os";
import path from "node:path";
import commandGuard, { GUARD, SHELL_TOOLS, check } from "./command-guard.mjs";

assert.ok(fs.existsSync(GUARD), `the guard script of this plugin: ${GUARD}`);
assert.deepEqual([...SHELL_TOOLS].sort(), ["bash", "powershell"]);

const tmp = fs.mkdtempSync(path.join(os.tmpdir(), "command-guard-"));
process.env.HOME = tmp;   // the guard records its client in the home
try {
  // The stub has the contract of hooks/pre-tool-use-guard.sh: the hook input on standard input, status 2 and
  // the reason on the error stream to refuse, status 0 to permit. It also writes the input into a file.
  const stub = path.join(tmp, "guard.sh");
  const seen = path.join(tmp, "seen.json");
  fs.writeFileSync(stub, `input="$(cat)"\nprintf '%s' "$input" > '${seen}'\n`
    + `case "$input" in *"git push"*) echo 'raspy guard: a push is refused' >&2; exit 2 ;; esac\nexit 0\n`);

  assert.deepEqual(check("git push origin main", tmp, stub), { block: true, reason: "raspy guard: a push is refused" });
  assert.deepEqual(JSON.parse(fs.readFileSync(seen, "utf8")),
    { tool_name: "Bash", tool_input: { command: "git push origin main" }, cwd: tmp }, "the input shape of Claude Code");
  assert.equal(check("ls -la", tmp, stub), null, "a permitted command runs");

  const failed = check("ls", tmp, path.join(tmp, "absent.sh"));
  assert.equal(failed.block, true, "a guard that cannot run refuses the command");
  assert.match(failed.reason, /could not run/);
  const broken = path.join(tmp, "broken.sh");
  fs.writeFileSync(broken, "exit 1\n");
  assert.equal(check("ls", tmp, broken).block, true, "a status that is not 0 and not 2 refuses the command");

  // The extension listens to tool_call only, and it sends each shell tool to the guard of this plugin.
  const handlers = {};
  commandGuard({ on: (event, handler) => { handlers[event] = handler; } });
  assert.deepEqual(Object.keys(handlers), ["tool_call"]);
  const call = (toolName, input) => handlers.tool_call({ toolName, toolCallId: "1", input }, { cwd: tmp });
  assert.equal(await call("read", { path: "git push origin main" }), undefined, "a tool that runs no shell command");
  assert.equal(await call("bash", { command: "" }), undefined, "an empty command");
  assert.equal(await call("bash", {}), undefined, "no command");
  for (const tool of SHELL_TOOLS) {
    // `git push --force` is refused in each repository and at each tier, so the real guard needs no setup.
    const result = await call(tool, { command: "git push --force origin topic" });
    assert.equal(result?.block, true, `${tool}: the guard refuses a force push`);
    assert.match(result.reason, /^raspy guard: /);
  }
} finally {
  fs.rmSync(tmp, { recursive: true, force: true });
}
console.log("command-guard: ok");
