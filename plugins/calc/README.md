# calc

An exact calculator for agents. A language model makes errors when it adds, counts or compares numbers. With this plugin the model does no arithmetic: each number in an answer comes from a tool call, and each call writes a signed receipt. A reader can check the receipt later.

The plugin has three tools. `evaluate` does exact arithmetic with fractions. `solve` finds the best solution of a linear model with integer variables. `verify` repeats a calculation and confirms the signature of its receipt.

The required code needs Python 3 and uses no package outside the standard library.

## What the plugin adds

| Part | What it does |
| --- | --- |
| `bin/raspy-calc` | The command. It has the three tools, two checks of receipts and the MCP server. |
| `.mcp.json` | Starts the MCP server `milp_calculator` (`raspy-calc mcp`) with the tools `evaluate`, `solve` and `verify`. |
| `skills/calc/` | The skill `calc`. It tells an agent when to call the calculator and how to cite a receipt. |
| `lib/raspy_calc/core.py` | The exact arithmetic of `evaluate`, the parser of expressions and the parser of models. |
| `lib/raspy_calc/exact.py` | The exact backend of `solve`: branch and bound with integers, standard library only. |
| `lib/raspy_calc/highs.py` | The HiGHS backend of `solve`. It runs only when Python can import scipy. |
| `lib/raspy_calc/receipts.py` | The receipt store and the HMAC signature. |
| `lib/raspy_calc/api.py` | The three tools and the exact check of a solution. |
| `lib/raspy_calc/tasks.py` | The plan of the ready tasks of a repository as rounds of work. |
| `lib/raspy_calc/cli.py`, `mcp.py` | The command and the MCP server. |

## Commands

| Command | What it does |
| --- | --- |
| `raspy-calc evaluate EXPR` | Calculates an expression with numbers, `+ - * /` and parentheses. `--places N` and `--rounding RULE` add a rounded display value. `EXPR` can also be a JSON request, and `-` reads the request from standard input. |
| `raspy-calc solve FILE` | Solves the model in a JSON file (`-` reads standard input). `--backend auto`, `exact` or `highs` selects the backend. `--node-limit N` sets the node limit. |
| `raspy-calc verify ID` | Confirms the signature of the receipt `ID` and repeats its calculation from the stored input. A file name or `-` gives a JSON request with a model and a solution. |
| `raspy-calc receipt ID` | Prints one receipt and its state: `valid`, `missing`, `forged`, `stale` or `mismatched`. |
| `raspy-calc gate FILE` | Finds each citation `[calc:<id>]` in a text file and checks each receipt and its signature. It prints the count of citations and each bad id. |
| `raspy-calc tasks PATH` | Plans the ready tasks of the repository at `PATH` as rounds of work. See "The plan of tasks". |
| `raspy-calc mcp` | The MCP server on standard input and output. |

`--json` gives JSON output. The exit code is 0 for a good result, 1 for a failed check, and 2 for a refusal or bad input.

```
raspy-calc evaluate '(1250 - 1000) / 1000 * 100' --places 1
raspy-calc solve model.json
raspy-calc verify s-0a1b2c3d4e5f6071
raspy-calc gate answer.txt
```

## The request of `evaluate`

The MCP tool and the JSON form of the command take a request with units and a source:

```
{"schema": "1", "task_id": "report", "source": "sales.csv", "operation": "add",
 "operands": [{"value": "0.10", "unit": "USD"}, {"value": "0.20", "unit": "USD"}],
 "display": {"places": 2, "rounding": "ROUND_HALF_EVEN"}}
```

Each value is a numeric string, for example `"0.10"` or `"1/3"`. The operations are `add`, `subtract`, `multiply`, `divide`, `sum`, `mean`, `median`, `min`, `max`, `compare`, `difference`, `percent`, `percent_change`, `convert`, `round`, `sqrt`, `count`, `set_compare` and `expression`. The tool refuses a number with no clear meaning: different units in one sum, an ambiguous unit, a mean with no denominator rule, a division by zero.

## The model of `solve`

| Field | Meaning |
| --- | --- |
| `schema`, `task_id`, `source` | Required. `schema` is `"1"`. `task_id` and `source` say what the numbers are for and where they come from. |
| `variables` | A list. Each variable has `id`, `domain` (`binary`, `integer` or `continuous`), `lb` and `ub`. An integer variable needs two finite bounds. `null` means no bound. |
| `objective` | `sense` (`min` or `max`), `coeff` (variable id to coefficient) and an optional `unit`. |
| `constraints` | A list. Each constraint has `id`, `coeff`, `sense` (`<=`, `>=` or `=`), `rhs` and an optional `unit`. |
| `backend` | Optional: `auto` (default), `exact` or `highs`. |
| `limits` | Optional: `nodes` (node limit), `seconds` (time limit) and `relative_gap` (HiGHS only). |
| `tolerances` | Optional: `feasibility` and `integrality`, for the check of a HiGHS solution. The default is `0.000001`. |

A number is an integer or a numeric string (`"0.1"`, `"1/3"`). The tool refuses a float that is not an integer value, because a float such as `0.1` is not exact.

This model selects the cheaper of two items when one item at least is necessary:

```
{"schema": "1", "task_id": "demo", "source": "README",
 "variables": [{"id": "a", "domain": "binary", "lb": 0, "ub": 1},
               {"id": "b", "domain": "binary", "lb": 0, "ub": 1}],
 "objective": {"sense": "min", "unit": "token", "coeff": {"a": 120, "b": 80}},
 "constraints": [{"id": "coverage", "coeff": {"a": 1, "b": 1}, "sense": ">=", "rhs": 1}]}
```

```
status: optimal (backend exact, 3 nodes) [calc:s-0a1b2c3d4e5f6071]
The search finished. Optimality is proven.
objective: 80 token
solution: a=0 b=1
check: verified
```

## The two backends

| Backend | Applies to | Needs | Proof |
| --- | --- | --- | --- |
| `exact` | A model where each variable is `integer` or `binary` with finite bounds. | The standard library. | The search uses only integers and fractions. The status `optimal` means that the search finished. |
| `highs` | A model with a continuous variable. | scipy. The plugin does not install it. | HiGHS calculates with floats. The exact check then tests its solution with fractions and the tolerances. |

`auto` selects `exact` for a pure integer model and `highs` for each other model. If the model needs HiGHS and Python cannot import scipy, the tool refuses the model and gives no number.

The exact backend is a depth-first branch and bound with bound propagation. It is for small models. Its results are deterministic: the same model gives the same solution. The statuses are:

| Status | Meaning |
| --- | --- |
| `optimal` | The search finished. Optimality is proven. |
| `infeasible` | The search finished. No point satisfies the model. |
| `limit` | The node limit (default 2,000,000) or the time limit stopped the search. The result has the best solution found, if there is one. Optimality is NOT proven. |

HiGHS can also give `unbounded`, `ambiguous` and `tool_failure`. A time limit is the only cause of a different result for the same model: give `limits.seconds` only when the time is more important.

After each solve with a solution, the tool makes the exact check: each bound, each integer value, each constraint and the objective value, with fractions. The result of the check is in the receipt (`result.check`).

## The plan of tasks

`raspy-calc tasks PATH` reads the task files of a repository and gives the rounds of work. The tasks of one round can run at the same time. The command is the first use of the solver for the tasks of the plugin `implement`, and it needs that plugin beside it: it starts the task reader of `implement`.

The data come from the task files only: the state, the scope and the dependencies of each task. The command estimates no time and no cost.

| Rule | In the integer program |
| --- | --- |
| A task runs one time. | The sum of its variables is 1. The variable `x_<task>_<round>` is 1 when the task runs in that round. |
| A task runs after each task that it depends on. | The round of the task is 1 or more above the round of that task. |
| Two tasks with scopes that overlap do not run together. A task with no scope runs alone. | In each round, the sum of the variables of such tasks is 1 or less. This is the scope rule of the goal forge. |
| A round has a limit of tasks. | In each round, the sum of all variables is `--slots` or less. |

| Parameter | Meaning |
| --- | --- |
| `PATH` | The checkout of the repository. |
| `--ref REF` | The Git ref that holds `docs/tasks/`. The default is `HEAD`. |
| `--slots N` | The most tasks in one round. The default is 2. Use the count of workers of the project. |
| `--drafts` | Plan the draft tasks also. Without it a draft waits, and each task that depends on a draft waits. |
| `--wide PATHS` | Scope paths that do not make two tasks clash, with commas. |
| `--json` | Print the plan as JSON. |

The command first calculates three lower bounds for the count of rounds: the longest chain of dependencies, the count of tasks divided by the slots, and the largest group of tasks that share a scope path. Then it asks the solver, for each count from the largest bound up, if a plan is possible. The first count with a plan is the smallest count when it is equal to a bound, or when the solver proved each smaller count infeasible. A second program then moves the tasks to the earliest rounds. Each program has a node limit and no time limit, so the same task files give the same plan.

```
raspy-calc tasks . --slots 2
4 tasks in 3 rounds with 2 slots [calc:s-5e70000ae02ae4d7].
This is the smallest count of rounds: each smaller count has no plan [calc:s-094184cec7d768c0].
The tasks start as early as possible [calc:s-80942842c259ceba].
Round 1:
  #1  Add the parser
  #2  Add the store
...
```

The plan says "as early as possible" only when the solver finished that search. When the solver stops at its node limit, the plan says so, and the plan is then valid but not proven best. The command does not read the tasks that are in work, and it starts no worker. `raspy-forge ready` of the plugin `implement` gives the tasks that are free now.

## Receipts

A receipt is a JSON file in the store. It records the tool version, the tool, the full input, the result, the backend and the status of a solve, the time and an HMAC. The store is the folder `RASPY_CALC_HOME`, or `${XDG_STATE_HOME:-~/.local/state}/raspy/calc`. The folder has the mode 0700, and the key file and each receipt have the mode 0600.

A valid receipt proves these things:

- This calculator, on this machine, made the calculation with the input in the receipt.
- No one changed the input or the result after that.
- For a solve: the solution satisfies each constraint and each bound, and the objective value is correct.

A receipt does not prove these things:

- That the input is correct. A wrong number from a source stays wrong.
- That a solution with the status `limit` is the best one. The proof of optimality is the solver status, and `verify` does not repeat the search.
- That the text next to a citation states the number of the receipt. `gate` checks the receipt, not the sentence.
- Protection from a process of the same user. Such a process can read the key and sign a false receipt.

A receipt that someone pastes into a conversation proves nothing. Check its id with `raspy-calc verify ID`. A receipt gives no permission to deploy, to buy or to change a thing.

## Tests

```
for f in tests/test_*.py; do python3 -m unittest discover -s tests -p "$(basename "$f")"; done
```

Each test file uses its own temporary store. `tests/test_highs.py` skips the tests of HiGHS when Python cannot import scipy.

## License

The plugin is MIT, as the repository.
