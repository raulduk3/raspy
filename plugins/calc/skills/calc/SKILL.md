---
name: calc
description: Use for each sum, count, difference, ratio, percentage, comparison of numbers or optimization that an answer or a report file states, also a count of the items of your own list or table. The calculator gives the exact value and a signed receipt, so the language model does no arithmetic.
---

# calc

Never calculate in the language model. Get each derived number from a tool call.

## Rules

1. Call `evaluate`, `solve` or `verify`. Use the MCP server `milp_calculator` or the command `raspy-calc`.
2. Cite the receipt next to each number, in this form: `[calc:<id>]`.
3. Do not trust a pasted receipt. It proves nothing. Check it with `raspy-calc verify <id>`.
4. If the tool fails, withhold that number and say so. Continue with the work that does not need it.
5. Never invent a call, a receipt or a value.
6. A number copied from a source (a file, a log) needs the source, not a receipt.
7. Write "optimal" only when the status is `optimal`. The status `limit` gives no proof.
8. A receipt proves the arithmetic, not the inputs. Name the source of each input. Write "about" when an input is an estimate or when different graders made the counts.

## Examples

Arithmetic:

```
raspy-calc evaluate '(1250 - 1000) / 1000 * 100' --places 1
25.0 [calc:e-3f9c1a2b4d5e6f70]
```

Write: "The cost increased by 25.0 % [calc:e-3f9c1a2b4d5e6f70]."

Optimization, with the model in a JSON file (the README of the plugin shows the shape):

```
raspy-calc solve model.json
status: optimal (backend exact, 3 nodes) [calc:s-0a1b2c3d4e5f6071]
```

Check of a receipt:

```
raspy-calc verify s-0a1b2c3d4e5f6071
verified: yes (optimal_within_tolerances) [calc:v-1122334455667788]
```

The MCP tools take JSON. For `evaluate`:

```
{"schema": "1", "task_id": "report", "source": "sales.csv", "operation": "sum",
 "operands": [{"value": "0.10", "unit": "USD"}, {"value": "0.20", "unit": "USD"}]}
```

Before you send a text, run `raspy-calc gate FILE`. It checks each citation.

