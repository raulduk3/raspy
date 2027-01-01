# TypeScript patterns

One example for each rule of `SKILL.md` that needs one.

## Branded types

```ts
type AgentId = string & { readonly __brand: "AgentId" };

function parseAgentId(input: string): AgentId {
  if (!isUUID(input)) throw new Error(`Invalid agent id: ${input}`);
  return input as AgentId;
}
```

Use the shape `readonly __brand: 'X'` only.

## Discriminated unions

```ts
// Don't. Contradictory states can exist.
type DiffState = { loading: boolean; diff?: GitDiff; error?: string };

// Do.
type DiffState =
  | { kind: "loading" }
  | { kind: "ready"; diff: GitDiff }
  | { kind: "error"; error: string };
```

Use one discriminant name (`kind`, `type` or `tag`) in the codebase.

## Constructive modeling

```ts
type NonEmpty<T> = [T, ...T[]];
type Pairs<T> = [T, T][];

// Don't: each caller must repeat the length check
function pickWinner(entries: string[]): string {
  if (entries.length === 0) throw new Error("no entries");
  return entries[Math.floor(Math.random() * entries.length)];
}

// Do: an empty value cannot exist
function pickWinner(entries: NonEmpty<string>): string {
  return entries[Math.floor(Math.random() * entries.length)];
}

// Narrow a plain T[] once
const isNonEmpty = <T>(arr: T[]): arr is NonEmpty<T> => arr.length > 0;

// Don't: a comment holds the invariant
type TimeRange = { start: Date; end: Date }; // start <= end

// Do: a negative range cannot be written
type TimeRange = { start: Date; durationMs: number };
```

- Keep `durationMs` a plain number. Brand it only if a raw number can be passed in its place.
- Put the derived view on top of the representation (`pairs.flat()`, a `rangeEnd()` helper).

## Simplest total type

```ts
const sum = (xs: number[]) => xs.reduce((a, b) => a + b, 0); // [] is 0: keep T[]

// Don't
function newestSession(sessions: Session[]): Session {
  return sessions.at(0)!;
}

// Do: a stronger input removes the assertion
function newestSession(sessions: NonEmpty<Session>): Session {
  return sessions[0];
}
```

The other total signature returns `Session | undefined`.

## `unknown`, not `any`

```ts
function handle(input: unknown) {
  if (typeof input === "object" && input !== null && "foo" in input) {
    // narrowed
  }
}
```

External data: RPC payloads, `JSON.parse`, `postMessage`, IPC, file contents, environment variables, database results.

## Schemas before guards

```ts
import { z } from "zod";

const UserSchema = z.object({
  id: z.string().uuid(),
  role: z.enum(["admin", "member"]),
});

type User = z.infer<typeof UserSchema>;

function parseUser(input: unknown): User {
  return UserSchema.parse(input);
}
```

- One schema owns validation. Do not keep a schema, a duplicate interface and a guard.
- Use `safeParse` when failure is an expected branch.
- Use the schema library that the repository has. Do not add a schema dependency for one guard.

## No `as` casts

```ts
// Don't
const user = data as User;

// Do: validate each field at the boundary, then cast
function parseUser(data: unknown): User {
  if (typeof data !== "object" || data === null) throw new Error("expected object");
  if (!("id" in data) || typeof data.id !== "string") throw new Error("expected id");
  // ... validate all fields
  return data as User;
}
```

To remove an `as`, find why TypeScript cannot infer the type:

- No discriminant: add one and use a discriminated union.
- Source type too wide (`Record<string, unknown>`): narrow it.
- Boundary with no types: add a parse function or a schema.
- Not expressible: use a branded type or `satisfies`.

## Narrowing order

```ts
function area(s: Shape): number {
  if ("radius" in s) return Math.PI * s.radius ** 2; // circle
  return s.width * s.height; // rect
}
```

## Type guards

```ts
function isCircle(s: Shape): s is Shape & { kind: "circle" } {
  return s.kind === "circle";
}
```

Prefer discriminant narrowing where it is possible.

## Exhaustiveness

```ts
// A switch that returns a value
function area(s: Shape): number {
  switch (s.kind) {
    case "circle":
      return Math.PI * s.radius ** 2;
    case "rect":
      return s.width * s.height;
    default: {
      const _exhaustive: never = s;
      return _exhaustive;
    }
  }
}

// A statement switch: the default arm ends with
//   const _exhaustive: never = s;
//   void _exhaustive;
```

## `satisfies`, not `as`

```ts
const bad = { theme: "dark", cols: 3 } as Config; // widens
const config = { theme: "dark", cols: 3 } satisfies Config; // config.theme is "dark"
```

## Boundary validation

- Wire formats (proto, JSON-RPC): parse with `ignoreUnknownFields`, so that a compatible change does not break old clients.
- Persisted JSON: a blob with a version, and a try/catch around the parse.
- Do not validate again deep in the call chain.

## Derived types

When a `.proto` file, an OpenAPI spec, a GraphQL schema or a database migration defines a shape, derive from the generated type.

```ts
// Don't: a duplicate shape
type CheckSummary = { totalCount: number; checks: { name: string; status: string }[] };

// Do
import type { ChecksMessage } from "<generated module>";
function renderChecks(s: Pick<ChecksMessage, "totalCount" | "checks">) {}
```

## Object arguments

```ts
// Don't
openFile(uri, { startLineNumber: 10, startColumn: 1, endLineNumber: 10, endColumn: 1 });

// Do
openFile({ uri, selection: { startLineNumber: 10, startColumn: 1, endLineNumber: 10, endColumn: 1 } });
```
