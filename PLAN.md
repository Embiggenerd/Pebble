# Toy Language Project Plan

A tree-walking interpreter for a small dynamically-typed language, written in Python.
Working name: **Pebble** (rename freely). Target: ~1,500–2,500 lines of Python by the end.

Assumes prior experience in Go/JavaScript; the goal is to learn idiomatic Python by
building something real.

---

## Goals

- Learn idiomatic Python: dataclasses, enums, `match`/`case`, comprehensions,
  generators, exceptions, protocols.
- Build a complete pipeline: source → tokens → AST → evaluation.
- End with a language that can run non-trivial programs (fibonacci, closures,
  a small linked-list implementation).

## Non-goals (for now)

- Performance. Tree-walking is slow; that's fine.
- A bytecode VM, garbage collector, or JIT (possible Phase 8+).
- Perfect error recovery in the parser. One good error at a time is enough.

---

## Language Sketch

```
// C-like syntax, dynamic types, first-class functions
let fib = fn(n) {
  if (n < 2) { return n; }
  return fib(n - 1) + fib(n - 2);
};

let nums = [1, 2, 3];
let doubled = map(nums, fn(x) { return x * 2; });

let person = {"name": "Ada", "age": 36};
print(person["name"]);
```

Types: integers, floats, strings, booleans, `nil`, arrays, hash maps, functions.
Semantics: lexical scoping, closures, everything is an expression where practical.

---

## Repo Layout

```
pebble/
├── PLAN.md
├── README.md
├── pyproject.toml
├── pebble/
│   ├── __init__.py
│   ├── tokens.py        # TokenType enum, Token dataclass
│   ├── lexer.py         # source → tokens
│   ├── ast.py           # AST node dataclasses
│   ├── parser.py        # tokens → AST (Pratt parser)
│   ├── objects.py       # runtime values (Integer, String, Function, ...)
│   ├── environment.py   # scopes / variable bindings
│   ├── evaluator.py     # AST → result
│   ├── builtins.py      # len, print, map, push, ...
│   └── repl.py          # interactive prompt
├── tests/
│   ├── test_lexer.py
│   ├── test_parser.py
│   └── test_evaluator.py
└── examples/
    ├── fib.peb
    ├── closures.peb
    └── linked_list.peb
```

---

## Phase 0 — Setup (1 evening)

- [ ] `git init`, create layout above.
- [ ] `pyproject.toml` with `pytest` and `ruff` as dev dependencies.
- [ ] Set up a `pebble` console entry point that launches the REPL.
- [ ] CI (GitHub Actions): run `pytest` and `ruff check` on push.

**Python skills:** project structure, packaging, tooling.

## Phase 1 — Lexer (1–2 evenings)

- [ ] `TokenType` as an `enum.Enum`; `Token` as a frozen `@dataclass`
      (type, literal, line, column).
- [ ] Lexer that handles: identifiers, keywords, integers, floats, strings,
      operators (`+ - * / == != < > <= >= = ! && ||`), delimiters
      (`( ) { } [ ] , ; :`), comments (`// ...`).
- [ ] Track line/column for error messages from day one — retrofitting hurts.
- [ ] Tests: table-driven, one input string → expected token list.

**Python skills:** enums, dataclasses, iterators (consider making the lexer a
generator that yields tokens).

## Phase 2 — AST + Parser (3–5 evenings, the hardest phase)

- [ ] AST nodes as dataclasses: `Program`, `LetStatement`, `ReturnStatement`,
      `ExpressionStatement`, `Identifier`, `IntegerLiteral`, `PrefixExpression`,
      `InfixExpression`, `IfExpression`, `FunctionLiteral`, `CallExpression`,
      `ArrayLiteral`, `HashLiteral`, `IndexExpression`.
- [ ] Pratt parser (top-down operator precedence): precedence table, prefix and
      infix parse functions registered per token type.
- [ ] Parse errors collect into a list with line/column; REPL prints them nicely.
- [ ] Tests: parse a string, assert on AST structure; test precedence
      (`a + b * c`, `-a * b`, `(a + b) * c`).

**Python skills:** `match`/`case` on node types, dict-of-functions dispatch,
first-class functions.

**Checkpoint:** you can parse `let x = fn(a, b) { return a + b; };` and
pretty-print the AST back to source.

## Phase 3 — Evaluator core (2–3 evenings)

- [ ] Runtime object system in `objects.py`: `Integer`, `Float`, `String`,
      `Boolean`, `Nil`, `ReturnValue`, `Error`.
- [ ] `Environment` class: a dict plus a pointer to an enclosing environment
      (this is your scope chain).
- [ ] Evaluate: literals, prefix/infix expressions, if/else, let, identifiers,
      return statements, blocks.
- [ ] Decide error strategy: Python exceptions with a `PebbleError` base class
      (recommended — practice the idiom) vs. error objects Monkey-style.
- [ ] Tests: `run("5 + 5") == 10`-style, plus error cases.

**Checkpoint:** the REPL evaluates arithmetic, booleans, conditionals, variables.

## Phase 4 — Functions & closures (2 evenings)

- [ ] `Function` runtime object: parameters, body, **captured environment**.
- [ ] Call expression evaluation: new environment whose parent is the function's
      captured env (not the caller's — this is what makes closures work).
- [ ] Recursion works via the environment lookup, no special casing.
- [ ] Tests: counters via closures, recursion (fib), higher-order functions.

**Checkpoint:** `examples/closures.peb` and `examples/fib.peb` run.

## Phase 5 — Collections & builtins (2 evenings)

- [ ] Arrays and hash maps: literals, index expressions, hashing rules
      (implement `__hash__`/`__eq__` on your runtime objects, or key by
      `(type, value)` tuples).
- [ ] Builtins: `print`, `len`, `first`, `rest`, `push`, `map`, `filter`, `str`.
- [ ] Tests for each builtin, including type-error cases.

**Checkpoint:** `examples/linked_list.peb` runs.

## Phase 6 — Strings, REPL polish, file runner (1–2 evenings)

- [ ] String concatenation and comparison; escape sequences in the lexer.
- [ ] `pebble run file.peb` and bare `pebble` for the REPL.
- [ ] REPL niceties: multiline input, `Ctrl-C` doesn't kill it, errors show
      line/column and a caret under the offending token.

## Phase 7 — Ship it (1 evening)

- [ ] README: language tour with runnable examples, install and usage.
- [ ] Tag `v0.1.0`.

---

## Stretch Goals (pick any, in rough difficulty order)

- `while`/`for` loops and assignment (`x = x + 1`) — mutation makes it feel real.
- String interpolation.
- `import` / modules.
- A formatter (`pebble fmt`) — reuses your AST and pretty-printer.
- Static type checker pass over the AST.
- Bytecode compiler + stack VM (this is effectively "part 2 of the book").

---

## Rules of Engagement (Python-learning guardrails)

1. **No manual loops where a comprehension reads better.** If you write
   `result = []` then `for ... result.append(...)`, pause and reconsider.
2. **Dataclasses over hand-rolled `__init__`.** Frozen ones where possible.
3. **Exceptions, not error returns.** You're not in Go anymore.
4. **Type-hint everything; run `ruff` and consider `mypy` in CI.** Hints on AST
   nodes and the evaluator pay for themselves immediately.
5. **Test each phase before starting the next.** The pipeline compounds —
   a flaky lexer makes parser bugs unfindable.

## References

- Peter Norvig, *(How to Write a (Lisp) Interpreter (in Python))* — read first, one afternoon.
- Thorsten Ball, *Writing an Interpreter in Go* — this plan's structure mirrors it; porting Go → Python is the exercise.
- Robert Nystrom, *Crafting Interpreters* — deeper theory, great chapter on Pratt parsing and closures.