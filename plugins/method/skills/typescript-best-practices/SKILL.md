---
name: typescript-best-practices
description: "Rules for types, casts, narrowing, boundary validation and tests in TypeScript. Apply them each time you write, read or edit a .ts or .tsx file."
paths: ["**/*.ts", "**/*.tsx"]
---

# TypeScript best practices

Apply the principle **Type System Discipline** first.

| Rule | Do this |
| --- | --- |
| Discriminated unions | Give each variant a `kind` literal, so that impossible states cannot exist. Do not use a bag of optional fields. |
| Branded types | Brand a primitive with `& { readonly __brand: "X" }`. Validate once at the boundary. |
| Constructive modeling | Build the shape so that the illegal value cannot be made: `[T, ...T[]]` for non-empty, `[T, T][]` for even length, `start` plus `duration` for a range. Do not use a runtime guard for this. |
| Simplest total type | Keep `T[]` while each operation on it is total. Use `NonEmpty<T>` only where the loose type forces `!`, a cast or a "should never happen" throw. |
| `unknown`, not `any` | External data is `unknown`. |
| Schemas before guards | Do not write a guard property by property. Use the runtime schema library of the repository and infer the type from the schema (`z.infer`). |
| No `as` casts | Cast only after validation. |
| Narrowing order | Discriminant switch, then `in`, then `typeof`/`instanceof`, then a type guard, then `as`. |
| Type guards | A guard must verify its claim. Name it `isX` or `hasX`. |
| Exhaustiveness | Write `const _exhaustive: never = x;` in each default arm. |
| `satisfies`, not `as` | It validates the value and keeps the literal types. |
| Boundary validation | Parse data where it enters, into a named domain type. `Record<string, unknown>` stops at that parse. Trust the types inside. See the principle **Boundary Discipline**. |
| Derived types | Use `Pick`, `Omit`, `Parameters`, `ReturnType`, `Awaited` or `typeof` before you declare a new interface. |
| Object arguments | Pass one object, not positional arguments. Exception: hot paths (render for each frame, tokenizers, parsers). |
| Real tests | Do not mock what you can run. Use the real test primitives of the framework, with leak and disposal checks. Verify UI in a build that runs. |
| Structured telemetry | Use the structured logger, with sufficient context to debug from an id. No `console.log` in shipped code. |

Examples: [references/patterns.md](references/patterns.md).
